# -*- coding: utf-8 -*-
""" ScriptObject PythonPart

Copyright © 2026 ALLPLAN FRANCE
"""

from __future__ import annotations

import hashlib
import math
import time

from typing      import cast
from dataclasses import dataclass

import NemAll_Python_AllplanSettings    as Settings
import NemAll_Python_ArchElements       as ArchElements
import NemAll_Python_BaseElements       as BaseElements
import NemAll_Python_BasisElements      as BasisElements
import NemAll_Python_Geometry           as Geometry
import NemAll_Python_IFW_ElementAdapter as ElementAdapter
import NemAll_Python_IFW_Input          as Input

from BaseScriptObject import BaseScriptObject
from BaseScriptObject import BaseScriptObjectData

from ScriptObjectInteractors.BaseFilterObject             import BaseFilterObject
from ScriptObjectInteractors.MultiElementSelectInteractor import MultiElementSelectInteractor
from ScriptObjectInteractors.MultiElementSelectInteractor import MultiElementSelectInteractorResult

from BuildingElement       import BuildingElement
from CreateElementResult   import CreateElementResult
from PythonPartTransaction import ConnectToElements
from PythonPartTransaction import PythonPartTransaction
from PythonPartUtil        import PythonPartUtil

from Utils.ElementFilter.FilterCollection import FilterCollection

DISPLAY_NAME = "PyElevationLabel"
TIER_TYPES = (ElementAdapter.DoorTier_TypeUUID, ElementAdapter.WindowTier_TypeUUID)

@dataclass(frozen=True, slots=True)
class WallContext:
    """ Values computed once per wall and shared by all its openings

    Attributes:
        adap:         adapter of the parent wall
        guid:         UUID of the parent wall
        axis:         axis line of the wall
        angle:        angle of the wall in the XY plane
        left:         distance from the left side of the wall
        right:        distance from the right side of the wall
        bearing_guid: UUID of the thickest layer (bearing layer)
        geo:          geometry of the wall as a string
    """
    adap:         ElementAdapter.BaseElementAdapter
    guid:         ElementAdapter.GUID
    axis:         Geometry.Line2D
    angle:        Geometry.Angle
    left:         float
    right:        float
    bearing_guid: ElementAdapter.GUID
    geo:          str

class CurrentDfFilter(BaseFilterObject):
    """ Accept only the elements of the active drawing file
    """
    def __init__(self) -> None:
        self._active_df = BaseElements.DrawingFileService.GetActiveFileNumber()

    def __call__(self,
                 element: ElementAdapter.BaseElementAdapter) -> bool:
        return element.GetDrawingfileNumber() == self._active_df


class OpeningElevationLabelScriptObject(BaseScriptObject):
    """ Definition of the script object class
    """
    def __init__(self,
                 build_ele:          BuildingElement,
                 script_object_data: BaseScriptObjectData) -> None:
        """ Initialization

        Args:
            build_ele:          building element with the parameter properties
            script_object_data: script object data
        """
        super().__init__(script_object_data)

        self.build_ele = cast(BuildingElement, build_ele)
        self.is_modification_mode = self.execution_event != Settings.ExecutionEvent.eCreation

        self.selection_result = MultiElementSelectInteractorResult()

        self.opening_analysed: list[ElementAdapter.GUID] = []
        self.wall_contexts: dict[ElementAdapter.GUID, WallContext] = {}

        self.element_filter = FilterCollection(and_filter=True)
        self.element_filter.append(Input.SelectionQuery([Input.QueryTypeID(t) for t in TIER_TYPES]))
        self.element_filter.append(CurrentDfFilter())

        self.base_pnt = Settings.AllplanGlobalSettings.GetOffsetPoint()
        self.build_ele.GeorefZOffset.value = self.base_pnt.Z

        self.readstate= BaseElements.eAttibuteReadState.ReadAllAndComputable


    def start_input(self) -> None:
        """ First input
        """
        if not self.is_modification_mode:

            self.script_object_interactor = MultiElementSelectInteractor(
                interactor_result= self.selection_result,
                ele_filter= self.element_filter,
                prompt_msg= "Select the elements"
                )

        else:
            pp = self.modification_ele_list.get_base_element_adapter(self.document)
            pp_uuid = pp.GetModelElementUUID()
            obs_ele = BaseElements.AssociationService.GetObservedElements(self.document, pp_uuid)

            # Observed elements still alive (the moved opening is null, the bearing layer should not be)
            valid = [o for o in obs_ele if not o.IsNull() and o.IsValid()]
            opening_alive = any(o == t for o in valid for t in TIER_TYPES)

            if not opening_alive:
                ifc_id = self.build_ele.OpeningIfcId.value

                # Wall tier -> total wall (WallUUID only as fallback)
                wall_adap = None

                if valid:
                    wall_adap = valid[0]

                    for _ in range(3):
                        if wall_adap == ElementAdapter.Wall_TypeUUID:
                            break

                        wall_adap = ElementAdapter.BaseElementAdapterParentElementService.GetParentElement(wall_adap)

                        if wall_adap is None:
                            break

                if (wall_adap is None or wall_adap.IsNull()) and self.build_ele.WallUUID.value:
                    wall_adap = ElementAdapter.BaseElementAdapter.FromGUID(
                        ElementAdapter.GUID.FromString(self.build_ele.WallUUID.value), self.document)

                if wall_adap is None or wall_adap.IsNull() or not ifc_id:
                    return

                children = ElementAdapter.BaseElementAdapterChildElementsService.GetChildModelElementsFromTree(wall_adap)

                for child in children:
                    if any(child == t for t in TIER_TYPES) \
                            and str(dict(child.GetAttributes(self.readstate)).get(683, "")) == ifc_id:

                        # Force the link: stale association out, new opening + surviving layers in
                        BaseElements.AssociationService.DeletePythonPartAssociation(self.document, pp_uuid)
                        BaseElements.AssociationService.AssociateElementsWithPythonPart(
                            doc= self.document,
                            elementUUID= [str(child.GetModelElementUUID()), *(str(o.GetModelElementUUID()) for o in valid)],
                            pythonPartUUID= pp_uuid
                            )
                        break

            # ----
            # Manual move of the PythonPart
            # ----

            if self.execution_event == Settings.ExecutionEvent.eMove:

                if self.build_ele.SkipMove.value:

                    # Move generated by the recreation after a connection event: ignore it
                    self.build_ele.SkipMove.value = False

                else:

                    move = self.modification_matrix.GetTranslationVector()
                    cos_a = math.cos(self.build_ele.WallAngle.value)
                    sin_a = math.sin(self.build_ele.WallAngle.value)

                    # Global move -> wall frame (inverse rotation)
                    self.build_ele.OffsetX.value += move.X * cos_a + move.Y * sin_a
                    self.build_ele.OffsetY.value += -move.X * sin_a + move.Y * cos_a

            # ----
            # Modification of connected element
            # ----

            elif self.execution_event == Settings.ExecutionEvent.eConnection:

                self.build_ele.SkipMove.value = True

                # Delete pythonpart if no more source opening (checked after the relink above)
                pp = self.modification_ele_list.get_base_element_adapter(self.document)
                pp_uuid = pp.GetModelElementUUID()
                obs_ele = BaseElements.AssociationService.GetObservedElements(self.document, pp_uuid)

                if not any(not o.IsNull() and o.IsValid() and any(o == t for t in TIER_TYPES) for o in obs_ele):
                    ele_adap_list = ElementAdapter.BaseElementAdapterList()
                    ele_adap_list.append(pp)
                    BaseElements.DeleteElements(self.document, ele_adap_list)

            self.script_object_interactor = None


    def start_next_input(self) -> None:
        """ Next inputs
        """
        if not self.is_modification_mode:
            self.script_object_interactor = None


    def execute(self) -> CreateElementResult:
        """ Execute the script

        Returns:
            created element result
        """

        # ----
        # Get parameters from the palette
        # ----

        annotate_doors = self.build_ele.AnnotateDoors.value
        annotate_windows = self.build_ele.AnnotateWindows.value

        # ----
        # Modification mode
        # ----

        if self.is_modification_mode:

            self.wall_contexts.clear()

            pp_uuid  = self.modification_ele_list.get_base_element_adapter(self.document).GetModelElementUUID()
            obs_ele = BaseElements.AssociationService.GetObservedElements(self.document, pp_uuid)

            valid = [o for o in obs_ele if not o.IsNull() and o.IsValid()]

            # Observed opening
            opening = next((o for o in valid if any(o == t for t in TIER_TYPES)), None)

            if opening is None or (wall_context := self.get_wall_context(opening)) is None:
                return CreateElementResult()

            self.create_pp(opening, wall_context)


        # ----
        # Creation mode
        # ----

        else:
            source_elements = self.selection_result.sel_elements

            for opening in source_elements:

                is_door = opening == ElementAdapter.DoorTier_TypeUUID
                is_window = opening == ElementAdapter.WindowTier_TypeUUID

                if not ((is_door and annotate_doors) or (is_window and annotate_windows)):
                    continue

                # if (opening := ElementAdapter.BaseElementAdapterParentElementService.GetParentElement(adap)) is None:
                #     continue

                opening_guid = opening.GetModelElementUUID()

                if opening_guid in self.opening_analysed:
                    continue

                if (wall_context := self.get_wall_context(opening)) is None:
                    continue

                self.opening_analysed.append(opening_guid)
                self.create_pp(opening, wall_context)

        return CreateElementResult()


    def create_pp(self,
                  opening:      ElementAdapter.BaseElementAdapter,
                  wall_context: WallContext) -> None:
        """ Create the pythonpart per opening

        Args:
            opening:      source element for association
            wall_context: context of the wall where the opening is located
        """

        # ----
        # Get parameters from the palette
        # ----

        elevation_mode = self.build_ele.ElevationMode.value
        has_georef = self.build_ele.GeorefPointOffset.value
        prefix_door = self.build_ele.PrefixDoor.value
        prefix_window = self.build_ele.PrefixWindow.value
        unit = self.build_ele.ValueUnit.value
        show_sign = self.build_ele.ShowSign.value
        wall_side = self.build_ele.Side.value
        label_offset = self.build_ele.LabelOffset.value

        text_props = BasisElements.TextProperties()
        text_props.Font = self.build_ele.TextFontId.value
        text_props.Height = self.build_ele.TextHeight.value
        text_props.Width = self.build_ele.TextHeight.value * 0.9
        text_props.FontStyles = self.build_ele.TextFontEmphasis.value
        text_props.Alignment = BasisElements.TextAlignment.eMiddleTop if wall_side else BasisElements.TextAlignment.eMiddleBottom

        decimal_count = self.build_ele.DecimalCount.value

        com_prop = self.build_ele.ComProps.value

        offset_x = self.build_ele.OffsetX.value
        offset_y = self.build_ele.OffsetY.value

        # ----
        # Get data from opening
        # ----

        opening_ele = BaseElements.GetElement(opening)

        if not hasattr(opening_ele, "Properties"):
            return

        plane_ref: ArchElements.PlaneReferences = opening_ele.Properties.PlaneReferences

        # Sill elevation (mm): relative to the document plane, or absolute
        if elevation_mode == "Relative":
            value = plane_ref.GetBottomElevation()
        else:
            value = plane_ref.GetAbsBottomElevation()

            if has_georef:
                value += self.base_pnt.Z

        # Unit: m | cm | mm
        value /= {"m": 1000.0, "cm": 10.0, "mm": 1.0}[unit]

        sign = "+" if show_sign and value > 0 else ""
        prefix = prefix_door if opening_ele.__class__.__name__ == "DoorOpeningElement" else prefix_window
        label = f"{prefix} {sign}{value:.{decimal_count}f}"

        # Local frame = reference line: X = position along the wall, Y = perpendicular offset
        mid_pnt = Geometry.Line2D(opening_ele.StartPoint, opening_ele.EndPoint).GetCenterPoint()
        local_x = Geometry.TransformCoord.PointLocal(wall_context.axis, mid_pnt).X

        if wall_side:   # Down: right edge (-Y)
            dist = wall_context.right - label_offset
        else:           # Up: left edge (+Y)
            dist = wall_context.left + label_offset

        # ----
        # Manual offset
        # ----

        axis = wall_context.axis
        self.build_ele.WallAngle.value = math.atan2(
            axis.EndPoint.Y - axis.StartPoint.Y,
            axis.EndPoint.X - axis.StartPoint.X
            )

        # ----
        # Text element
        # ----

        text_ele = BasisElements.TextElement(com_prop, text_props, label, Geometry.Point2D(0, dist))

        # ----
        # Placement matrix
        # ----

        placement_matrix = Geometry.Matrix3D()
        placement_matrix.Translate(Geometry.Vector3D(local_x + offset_x, offset_y, 0))
        placement_matrix.Rotation(
            Geometry.Line3D(Geometry.Point3D(0, 0, 0), Geometry.Point3D(0, 0, 1)),
            wall_context.angle
            )
        placement_matrix.Translate(Geometry.Vector3D(wall_context.axis.StartPoint.X, wall_context.axis.StartPoint.Y, 0))

        # ----
        # Save parameters to the palette
        # ----

        self.build_ele.TimeStamp.value = time.time()
        opening_attrs = dict(opening.GetAttributes(self.readstate))
        self.build_ele.OpeningIfcId.value = str(opening_attrs.get(683, ""))
        self.build_ele.WallUUID.value = str(wall_context.guid)

        # Global origin of the PythonPart, reused by the next manual move
        origin_vec = placement_matrix.GetTranslationVector()
        self.build_ele.InputPoint.value = Geometry.Point3D(origin_vec.X, origin_vec.Y, 0)

        # ----
        # Association
        # ----

        hash_parts = [
            wall_context.geo
            ]
        hash_input = "|".join(hash_parts)
        self.build_ele.SourceElementHash.value = hashlib.sha224(hash_input.encode()).hexdigest()

        # ----
        # Create pythonpart
        # ----

        pyp_util = PythonPartUtil(common_props= com_prop)
        pyp_util.add_pythonpart_view_2d(text_ele)
        pythonpart = pyp_util.create_pythonpart(
            build_ele= self.build_ele,
            placement_matrix= placement_matrix,
            type_display_name= DISPLAY_NAME
            )

        # ----
        # PythonPart transaction
        # ----

        pyp_transaction = PythonPartTransaction(self.document)
        connect_to_elements = ConnectToElements([
            str(opening.GetModelElementUUID()),
            str(wall_context.bearing_guid)
            ])
        pyp_transaction.connect_to_ele = connect_to_elements

        pyp_transaction.execute(
            placement_matrix= Geometry.Matrix3D(),
            view_world_projection= self.coord_input.GetViewWorldProjection(),
            model_ele_list= pythonpart,
            modification_ele_list= self.modification_ele_list
            )


    def get_wall_context(self,
                         opening_adap: ElementAdapter.BaseElementAdapter) -> WallContext | None:
        """ Return the cached context of the wall hosting the opening

        Args:
            opening_adap: door or window adapter

        Returns:
            wall context, or None if the wall geometry is not usable
        """
        # Climb: layer -> opening -> total wall
        wall_adap = opening_adap

        for _ in range(5):
            wall_adap = ElementAdapter.BaseElementAdapterParentElementService.GetParentElement(wall_adap)

            if wall_adap is None:
                return None

            if wall_adap.GetElementAdapterType().GetTypeName() == "Wall_TypeUUID":
                break
        else:
            return None

        # Parent wall UUID
        wall_guid = wall_adap.GetModelElementUUID()

        if (ctx := self.wall_contexts.get(wall_guid)) is not None:
            return ctx

        # Reference line straight from the wall adapter (Line2D | Arc2D | None)
        if (wall_axis := ElementAdapter.AxisElementAdapter(wall_adap).GetAxis()) is None \
                or not isinstance(wall_axis, Geometry.Line2D):
            return None     # curved walls: not handled yet

        # Layers: footprint without opening cut-outs for the edges, model geometry for the hash
        offsets: list[float] = []
        geos:    list[str]   = []
        bearing_guid = None
        max_thick = 0.0

        for tier in ElementAdapter.BaseElementAdapterChildElementsService.GetTierElements(wall_adap):
            footprint = tier.GetGroundViewArchitectureElementGeometry()

            # Signed perpendicular distance to the reference line (local Y, positive = left)
            tier_offsets = [Geometry.TransformCoord.PointLocal(wall_axis, pnt).Y for pnt in footprint.Points]
            offsets.extend(tier_offsets)

            # Bearing layer = thickest one
            if (thick := max(tier_offsets) - min(tier_offsets)) > max_thick:
                max_thick = thick
                bearing_guid = tier.GetModelElementUUID()

            geos.append(repr(tier.GetModelGeometry()))
        if not offsets:
            return None

        context = WallContext(
            adap= wall_adap,
            guid= wall_guid,
            axis= wall_axis,
            angle= wall_axis.GetAngle(),
            left= max(offsets),
            right= min(offsets),
            bearing_guid= bearing_guid,
            geo= "|".join([repr(wall_axis), *geos]),
            )

        self.wall_contexts[wall_guid] = context

        return context
