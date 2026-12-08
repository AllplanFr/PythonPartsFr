# -*- coding: utf-8 -*-
""" CircularReinforcement using ScriptObject PythonPart

Copyright © 2026 ALLPLAN FRANCE - Christophe MAIGNAN
"""

from __future__ import annotations

import math

from typing import cast

import NemAll_Python_BaseElements    as BaseElements
import NemAll_Python_BasisElements   as BasisElements
import NemAll_Python_Geometry        as Geometry
import NemAll_Python_AllplanSettings as Settings
import NemAll_Python_Reinforcement   as Reinforcement

from BuildingElement              import BuildingElement
from CreateElementResult          import CreateElementResult
from HandleProperties             import HandleProperties
from PythonPartUtil               import PythonPartUtil
from BuildingElementAttributeList import BuildingElementAttributeList

from BaseScriptObject import BaseScriptObject
from BaseScriptObject import BaseScriptObjectData

from TypeCollections.HandleList   import HandleList
from TypeCollections.ModelEleList import ModelEleList

from Utils.HandleCreator                import HandleCreator
from Utils.Geometry.TransformationStack import TransformationStack

from StdReinfShapeBuilder                              import LinearBarPlacementBuilder
from StdReinfShapeBuilder.BarShapeSideDataList         import BarShapeSideDataList
from StdReinfShapeBuilder.ReinforcementShapeProperties import ReinforcementShapeProperties

TOLERANCE = 1E-6
DISPLAY_NAME = "PyCircularRebar"


class MyScriptObject(BaseScriptObject):
    """ Implementation of the class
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

        self.com_prop = BaseElements.CommonProperties()
        self.reinf_prop = BaseElements.CommonProperties()

        self.text_prop = BasisElements.TextProperties()
        self.text_prop.Alignment = BasisElements.TextAlignment.eMiddleTop
        self.text_prop.IsScaleDependent = True


    def start_input(self) -> None:
        """ First input
        """
        self.script_object_interactor = None


    def execute(self) -> CreateElementResult:
        """ Execute the script

        Returns:
            created element result
        """

        # ----
        # Get insertion matrix for text rotation
        # ----

        if self.is_modification_mode:

            insert_matrix = self.build_ele.get_insert_matrix()
            insert_angle = self.get_z_angle(insert_matrix)

            if insert_angle > TOLERANCE:
                self.text_prop.TextAngle = Geometry.Angle.FromDeg(-insert_angle)

        # ----
        # Get parameters from the palette
        # ----

        zone_name = self.build_ele.ZoneName.value

        center_point = Geometry.Point2D()
        inner_radius = self.build_ele.InnerRadius.value
        outer_radius = self.build_ele.OuterRadius.value
        rotation_from = self.build_ele.RotationFrom.value
        rotation = self.build_ele.Rotation.value
        bottom_plane = self.build_ele.BottomPlane.value
        z_offset = bottom_plane.GetAbsBottomElevation()
        max_angle = self.build_ele.MaxAngle.value

        is_circular = self.build_ele.CircularRebarCheckBox.value
        is_radial = self.build_ele.RadialRebarCheckBox.value

        concrete_cover = self.build_ele.ReinfConcreteCover.value
        circ_max_rebar_length = self.build_ele.CircularMaxBarLength.value
        circ_rebar_diam = self.build_ele.CircularBarDiameter.value

        form_choice = self.build_ele.FormRadioGroup.value
        distribution_direction = self.build_ele.DistributionDirection.value

        has_distribution = self.build_ele.DistributionCheckBox.value
        distrib_type = self.build_ele.DistribTypeRadioGroup.value
        distrib_count = self.build_ele.DistribCount.value
        distrib_spacing = self.build_ele.DistribSpacing.value
        distrib_height = self.build_ele.DistribHeight.value

        zone_count = self.build_ele.ZoneCount.value
        zone_gap = self.build_ele.ZoneGap.value

        if not (is_circular and form_choice == 'A'):
            zone_count = min(zone_count, self.get_max_zone_count())
            self.build_ele.ZoneCount.value = zone_count

        show_text = self.build_ele.ShowTextCheckBox.value
        self.text_prop.Font = self.build_ele.FontId.value
        self.text_prop.Height = self.build_ele.FontHeight.value
        self.text_prop.Width = self.build_ele.FontHeight.value * 0.9

        self.com_prop = self.build_ele.CommonProp.value
        self.reinf_prop = self.build_ele.ReinfProp.value

        # ----
        # Reinforcement helpers
        # ----

        arc_list: list[tuple[int, Geometry.Arc2D]] = []

        radii = self.get_radii()

        # Radial or no reinforcement: the opening comes from the palette
        if not is_circular:

            zone_angle = float(Geometry.Angle.FromDeg(max_angle))
            gap_angle = float(Geometry.Angle.FromDeg(zone_gap))
            zones = self.build_zone_layout(zone_angle, gap_angle, zone_count)

        # Form A
        elif form_choice == 'A':

            zone_angle = 0.0
            for radius in radii:
                end_angle = float(self.get_end_angle(radius, circ_max_rebar_length))
                zone_angle = max(zone_angle, end_angle)

                arc_list.append((
                    len(arc_list) + 1,
                    Geometry.Arc2D(center_point, radius, radius, 0, 0, end_angle, True)
                    ))

            zones = [(0.0, zone_angle)]

        # Form B
        else:

            zone_angle = float(self.get_end_angle(max(radii), circ_max_rebar_length))
            gap_angle = float(Geometry.Angle.FromDeg(zone_gap))
            zones = self.build_zone_layout(zone_angle, gap_angle, zone_count)

            for start, extent in zones:

                # A reduced zone has new bar shapes, so it needs new position numbers
                is_reduced = extent < zone_angle - TOLERANCE
                position_offset = len(radii) if is_reduced else 0

                for idx, radius in enumerate(radii):
                    arc_list.append((
                        idx + 1 + position_offset,
                        Geometry.Arc2D(center_point, radius, radius, 0, start, start + extent, True)
                        ))

        array_end = zones[-1][0] + zones[-1][1]
        array_end_deg = Geometry.Angle(array_end).Deg

        # ----
        # Transformation stack
        # ----

        trans_stack = TransformationStack()

        match rotation_from:
            case 0:
                global_rotation = rotation - array_end_deg
            case 1:
                global_rotation = rotation - array_end_deg / 2
            case 2:
                global_rotation = rotation

        trans_stack.rotate_z(global_rotation)

        # ----
        # Geometry
        # ----

        model_ele_list = ModelEleList(
            com_prop= self.com_prop,
            trans_stack= trans_stack
            )

        geometries = []

        first_inner_arc = Geometry.Arc2D()
        first_outer_arc = Geometry.Arc2D()

        for zone_idx, (start, extent) in enumerate(zones):
            end = start + extent

            inner_arc = Geometry.Arc2D(center_point, inner_radius, inner_radius, 0, start, end, True)
            outer_arc = Geometry.Arc2D(center_point, outer_radius, outer_radius, 0, start, end, True)

            # Inner and outer arcs plus start and end lines of the zone
            geometries += [
                inner_arc,
                outer_arc,
                Geometry.Line2D(inner_arc.StartPoint, outer_arc.StartPoint),
                Geometry.Line2D(inner_arc.EndPoint, outer_arc.EndPoint),
                ]

            # Keep the arcs of the first zone for the symbols below
            if zone_idx == 0:
                first_inner_arc = inner_arc
                first_outer_arc = outer_arc

        # Middle line of the first zone
        ref_mid_line = Geometry.Line2D(
            center_point,
            first_outer_arc.GetPoint(Geometry.Angle(zones[0][1] / 2))
            )

        # Symbol marking the start point of the distribution direction
        if not distribution_direction:
            dir_circle_center = first_inner_arc.StartPoint
        else:
            dir_circle_center = first_outer_arc.StartPoint

        dir_circle = Geometry.Arc2D(dir_circle_center, 250)

        geometries += [
            ref_mid_line,
            dir_circle,
            ]

        for geo in geometries:
            model_ele_list.append_geometry_2d(geo)

        # ----
        # Save parameters into the palette
        # ----

        self.build_ele.OuterArcLength.value = zone_angle * outer_radius
        self.build_ele.InnerArcLength.value = zone_angle * inner_radius

        if is_circular:
            self.build_ele.MaxAngle.value = Geometry.Angle(zone_angle).Deg

        # ----
        # Text
        # ----

        if show_text:
            text_origin = ref_mid_line.EndPoint
            text_origin *= trans_stack.trans_matrix.ReduceZDimension()
            text = BasisElements.TextElement(self.com_prop, self.text_prop, zone_name, text_origin)
            model_ele_list.append(text)

        # ----
        # Reinforcement
        # ----

        reinforcement = []

        if is_radial:

            reinforcement += self.build_radial_placements(
                zones= zones,
                zone_angle= zone_angle,
                global_rotation= global_rotation,
                z_offset= z_offset
                )

        elif is_circular:

            shape_properties = ReinforcementShapeProperties.rebar(
                diameter= circ_rebar_diam,
                bending_roller= 4,
                steel_grade= -1,
                concrete_grade= -1,
                bending_shape_type= Reinforcement.BendingShapeType.BarWithArc
                )

            for position, arc in arc_list:

                arc = Geometry.Rotate(arc, Geometry.Point2D(), Geometry.Angle.FromDeg(global_rotation))

                shape_data = BarShapeSideDataList([0, (arc, 0), 0])

                shape_builder = Reinforcement.ReinforcementShapeBuilder()
                shape_builder.AddSides(shape_data)

                shape = shape_builder.CreateShape(shape_properties)
                shape.Move(Geometry.Vector3D(0, 0, z_offset))

                if has_distribution:
                    if distrib_type == 0:
                        placement = LinearBarPlacementBuilder.create_linear_bar_placement_from_to_by_count(
                            position= position,
                            shape= shape,
                            from_point= Geometry.Point3D(),
                            to_point= Geometry.Point3D(0, 0, distrib_height),
                            concrete_cover_left= concrete_cover,
                            concrete_cover_right= concrete_cover,
                            bar_count= distrib_count
                            )
                    else:
                        placement = LinearBarPlacementBuilder.create_linear_bar_placement_from_to_by_dist(
                            position= position,
                            shape= shape,
                            from_point= Geometry.Point3D(),
                            to_point= Geometry.Point3D(0, 0, distrib_height),
                            concrete_cover_left= concrete_cover,
                            concrete_cover_right= concrete_cover,
                            bar_distance= distrib_spacing
                            )

                else:
                    placement = Reinforcement.BarPlacement(
                        positionNumber= position,
                        barCount= 1,
                        distVec= Geometry.Vector3D(),
                        startPnt= Geometry.Point3D(),
                        endPnt= Geometry.Point3D(),
                        bendingShape= shape
                        )

                placement.SetCommonProperties(self.reinf_prop)
                reinforcement.append(placement)

        # ----
        # Attributes
        # ----

        attr_list = BuildingElementAttributeList()
        attr_list.add_attributes_from_parameters(self.build_ele)

        # ----
        # Create PythonPart
        # ----

        pyp_util = PythonPartUtil(common_props= self.com_prop)
        pyp_util.add_pythonpart_view_2d(model_ele_list)
        pyp_util.add_reinforcement_elements(reinforcement)
        pyp_util.add_attribute_list(attr_list)
        pythonpart = pyp_util.create_pythonpart(
                build_ele= self.build_ele,
                type_display_name= DISPLAY_NAME
                )

        return CreateElementResult(
            elements= pythonpart,
            handles= self.create_handles()
            )


    def create_handles(self) -> list[HandleProperties]:
        """ Create the handles

        Returns:
            handles
        """
        handle_trans_stack = TransformationStack()
        handle_trans_stack.rotate_z(self.build_ele.Rotation.value)

        handle_list = HandleList(trans_stack= handle_trans_stack)

        HandleCreator.x_distance(
            handle_list= handle_list,
            name= "InnerRadius",
            handle_point= Geometry.Point3D(self.build_ele.InnerRadius.value, 0, 0),
            ref_point= Geometry.Point3D()
            )

        HandleCreator.x_distance(
            handle_list= handle_list,
            name= "OuterRadius",
            handle_point= Geometry.Point3D(self.build_ele.OuterRadius.value, 0, 0),
            ref_point= Geometry.Point3D()
            )

        handle_list_rot = HandleList()

        # ----
        # Rotation handle
        # ----

        handle_point = Geometry.Point3D(self.build_ele.InnerRadius.value / 2, 0, 0)
        rotation_axis = Geometry.Line3D(Geometry.Point3D(), Geometry.Point3D(0, 0, 1))
        rotation_angle = Geometry.Angle.FromDeg(self.build_ele.Rotation.value)
        transformation_matrix = Geometry.Matrix3D()
        transformation_matrix.SetRotation(rotation_axis, rotation_angle)
        handle_point *= transformation_matrix

        HandleCreator.angle(
            handle_list= handle_list_rot,
            name= "Rotation",
            handle_point= handle_point,
            ref_point= Geometry.Point3D(),
            angle_placement= Geometry.AxisPlacement3D()
            )

        # ----
        # Zone opening handle (radial rebars only)
        # ----

        if self.build_ele.RadialRebarCheckBox.value:

            # Zone layout, same rules as in execute
            zone_angle = float(Geometry.Angle.FromDeg(self.build_ele.MaxAngle.value))
            gap_angle = float(Geometry.Angle.FromDeg(self.build_ele.ZoneGap.value))
            zone_count = min(self.build_ele.ZoneCount.value, self.get_max_zone_count())
            zones = self.build_zone_layout(zone_angle, gap_angle, zone_count)

            array_end_deg = Geometry.Angle(zones[-1][0] + zones[-1][1]).Deg

            match self.build_ele.RotationFrom.value:
                case 0:
                    global_rotation = self.build_ele.Rotation.value - array_end_deg
                case 1:
                    global_rotation = self.build_ele.Rotation.value - array_end_deg / 2
                case _:
                    global_rotation = self.build_ele.Rotation.value

            # Start edge of the first zone: X axis of the angle placement
            start_edge = math.radians(global_rotation)

            # End edge of the first zone: location of the handle
            end_edge = start_edge + zones[0][1]
            handle_radius = self.build_ele.InnerRadius.value / 2

            angle_placement = Geometry.AxisPlacement3D(
                Geometry.Point3D(),
                Geometry.Vector3D(math.cos(start_edge), math.sin(start_edge), 0),
                Geometry.Vector3D(0, 0, 1)
                )

            HandleCreator.angle(
                handle_list= handle_list_rot,
                name= "MaxAngle",
                handle_point= Geometry.Point3D(
                    handle_radius * math.cos(end_edge),
                    handle_radius * math.sin(end_edge),
                    0
                    ),
                ref_point= Geometry.Point3D(),
                angle_placement= angle_placement
                )

        handle_list.extend(handle_list_rot)

        return handle_list


    def on_control_event(self,
                         event_id: int) -> bool:
        """ Handles the on control event

        Called when an event is triggered by a palette control (ex. button).

        Args:
            event_id: event id of the clicked button control

        Returns:
            True, when palette should be updated. False otherwise.
        """
        interval_value = 1

        match event_id:

            case self.build_ele.MINUS_COUNT:
                self.build_ele.ZoneCount.value = max(
                    1,
                    self.build_ele.ZoneCount.value - interval_value
                    )

            case self.build_ele.PLUS_COUNT:
                self.build_ele.ZoneCount.value = min(
                    self.get_max_zone_count(),
                    self.build_ele.ZoneCount.value + interval_value
                    )

            case self.build_ele.OPTIMIZE_GEOMETRY:
                self.optimize_geometry()

            case self.build_ele.HOOK_ROT_MINUS:
                self.build_ele.RadialHookRotation.value = (self.build_ele.RadialHookRotation.value - 90) % 360

            case self.build_ele.HOOK_ROT_PLUS:
                self.build_ele.RadialHookRotation.value = (self.build_ele.RadialHookRotation.value + 90) % 360

        return True


    def parse_spacing_expression(self,
                                 expr: str) -> list[float]:
        """ Transform an expression like: '250 ; 3*200 ; 175'
        into: [250.0, 200.0, 200.0, 200.0, 175.0]

        Args:
            expr: expression to parse

        Returns:
            list of spacing values

        Raises:
            ValueError: if the expression is invalid
        """
        result: list[float] = []

        for token in expr.split(";"):
            token = token.strip().replace(" ", "").replace(",", ".")

            if not token:
                continue

            if "*" in token:
                parts = token.split("*")
                if len(parts) != 2:
                    raise ValueError(f"Invalid spacing token: '{token}'")

                repeat_count = int(parts[0])
                spacing_value = float(parts[1])

                if repeat_count <= 0:
                    raise ValueError(f"Invalid repetition count: '{token}'")

                for _ in range(repeat_count):
                    result.append(spacing_value)
            else:
                result.append(float(token))

        if not result:
            raise ValueError("The spacing expression is empty.")

        return result


    def build_radii(self,
                    radius_min:   float,
                    radius_max:   float,
                    spacing_expr: str,
                    direction:    bool) -> list[float]:
        """ Build the list of radii according to the spacing rule.

        If the spacing expression contains a single value, that spacing is
        repeated until the maximum radius is reached. If the spacing
        expression contains multiple values, the sequence is applied once
        and the construction stops as soon as the next radius would exceed
        the maximum radius.

        Args:
            radius_min:   starting radius
            radius_max:   maximum allowed radius
            spacing_expr: text expression describing the spacing pattern
            direction:    0 => "inside to outside" | 1 => "outside to inside"

        Returns:
            list of radii generated from the spacing pattern

        Raises:
            ValueError: if the spacing expression cannot be parsed
        """
        spacings = self.parse_spacing_expression(spacing_expr)

        # Inside to outside
        if not direction:

            radii = [radius_min]
            current_radius = radius_min

            if len(spacings) == 1:
                spacing = spacings[0]

                if spacing <= 0:
                    raise ValueError("The spacing value must be greater than zero.")

                while True:
                    next_radius = current_radius + spacing
                    if next_radius > radius_max:
                        break

                    radii.append(next_radius)
                    current_radius = next_radius

            else:
                for spacing in spacings:
                    if spacing <= 0:
                        raise ValueError("Each spacing value must be greater than zero.")

                    next_radius = current_radius + spacing
                    if next_radius > radius_max:
                        break

                    radii.append(next_radius)
                    current_radius = next_radius

        # Outside to inside
        else:

            radii = [radius_max]
            current_radius = radius_max

            if len(spacings) == 1:
                spacing = spacings[0]

                if spacing <= 0:
                    raise ValueError("The spacing value must be greater than zero.")

                while True:
                    next_radius = current_radius - spacing
                    if next_radius < radius_min:
                        break

                    radii.append(next_radius)
                    current_radius = next_radius

            else:
                for spacing in spacings:
                    if spacing <= 0:
                        raise ValueError("Each spacing value must be greater than zero.")

                    next_radius = current_radius - spacing
                    if next_radius < radius_min:
                        break

                    radii.append(next_radius)
                    current_radius = next_radius

        return radii


    def get_end_angle(self,
                      radius:     float,
                      arc_length: float) -> Geometry.Angle:
        """ Calculate the end angle from a radius and an arc length.

        The returned value is an Allplan ``Angle`` object expressed in
        radians internally. It can be passed directly to Allplan geometry
        workflows or converted with ``float(...)`` when needed.

        Args:
            radius:     arc radius
            arc_length: target arc length

        Returns:
            end angle as an Allplan ``Angle`` object

        Raises:
            ValueError: if the radius is less than or equal to zero
        """
        if radius <= 0:
            raise ValueError("The radius must be greater than zero.")

        return Geometry.Angle(arc_length / radius)


    def build_zone_layout(self,
                          zone_angle: float,
                          gap_angle:  float,
                          zone_count: int) -> list[tuple[float, float]]:
        """ Build the angular layout of the zones in a closed circle.

        A zone is only created if it starts before ``360° - gap``. The extent
        of the last zone is reduced so that it never overlaps the first one.

        Args:
            zone_angle: angular extent of one full zone (radians)
            gap_angle:  angular gap between two zones (radians)
            zone_count: requested number of zones

        Returns:
            list of (start angle, extent) in radians, one per zone
        """
        full_circle = float(Geometry.Angle.FromDeg(360))
        pitch = zone_angle + gap_angle

        zones: list[tuple[float, float]] = []

        for zone_idx in range(zone_count):
            start = zone_idx * pitch
            available = full_circle - gap_angle - start

            if available <= TOLERANCE:
                break

            zones.append((start, min(zone_angle, available)))

        return zones


    def get_radii(self) -> list[float]:
        """ Build the rebar radii from the palette parameters.

        Returns:
            list of rebar radii
        """
        return self.build_radii(
            radius_min= self.build_ele.InnerRadius.value + self.build_ele.ReinfConcreteCover.value,
            radius_max= self.build_ele.OuterRadius.value - self.build_ele.ReinfConcreteCover.value,
            spacing_expr= self.build_ele.CircularBarSpacing.value,
            direction= self.build_ele.DistributionDirection.value
            )


    def get_max_zone_count(self) -> int:
        """ Get the maximum number of zones that fit in a closed circle.

        Zone k exists as long as ``k * pitch < 360° - gap``, where the pitch
        is the zone angle plus the gap.

        Returns:
            maximum number of zones (at least 1)
        """
        if self.build_ele.CircularRebarCheckBox.value:
            # Circular rebars (form B): the angle comes from the longest arc
            zone_angle = float(self.get_end_angle(
                max(self.get_radii()),
                self.build_ele.CircularMaxBarLength.value
                ))
        else:
            # Radial or no rebars: the angle comes from the palette
            zone_angle = float(Geometry.Angle.FromDeg(self.build_ele.MaxAngle.value))

        gap_angle = float(Geometry.Angle.FromDeg(self.build_ele.ZoneGap.value))
        full_circle = float(Geometry.Angle.FromDeg(360))

        pitch = zone_angle + gap_angle
        available = full_circle - gap_angle - TOLERANCE

        if available <= 0 or pitch <= 0:
            return 1

        return max(1, math.ceil(available / pitch))


    def build_radial_placements(self,
                                zones:           list[tuple[float, float]],
                                zone_angle:      float,
                                global_rotation: float,
                                z_offset:        float) -> list[Reinforcement.BarPlacement]:
        """ Build the radial bar placements of all zones.

        The first and the last bar are parallel to the zone edges when they lie
        on the cover limit, so that their cover is constant along the bar. The
        other bars are radial.

        The bar shapes are built once in a local frame (bar along the X axis, hook
        rotation already applied). Each bar is a copy of a reference shape moved
        by one matrix (rotation around Z + elevation).

        Args:
            zones:           (start angle, extent) of each zone in radians
            zone_angle:      angle of a full zone in radians
            global_rotation: global rotation of the element in degrees
            z_offset:        elevation of the bottom plane

        Returns:
            radial rebar placements

        Raises:
            ValueError: if the bar inner radius is less than or equal to the concrete cover.
        """
        concrete_cover = self.build_ele.ReinfConcreteCover.value
        start_radius = self.build_ele.InnerRadius.value + concrete_cover
        end_radius = self.build_ele.OuterRadius.value - concrete_cover
        rebar_length = self.build_ele.RadialBarLength.value
        rebar_diam = self.build_ele.RadialBarDiameter.value
        from_inside = not self.build_ele.DistributionDirection.value

        hook_rotation = self.build_ele.RadialHookRotation.value
        has_start_hook = self.build_ele.RadialHasStartHook.value
        start_hook_angle = self.build_ele.RadialStartHookAngle.value
        start_hook_length = self.build_ele.RadialStartHookLength.value

        has_end_hook = self.build_ele.RadialHasEndHook.value
        end_hook_angle = self.build_ele.RadialEndHookAngle.value
        end_hook_length = self.build_ele.RadialEndHookLength.value

        rebar_placement_mode = self.build_ele.RadialTypeRadioGroup.value
        rebar_placement_count = self.build_ele.RadialBarCount.value
        rebar_placement_angle = self.build_ele.RadialBarAngle.value
        rebar_placement_spacing = self.build_ele.RadialBarSpacing.value

        has_distribution = self.build_ele.DistributionCheckBox.value
        distrib_type = self.build_ele.DistribTypeRadioGroup.value
        distrib_count = self.build_ele.DistribCount.value
        distrib_spacing = self.build_ele.DistribSpacing.value
        distrib_height = self.build_ele.DistribHeight.value

        # Actual radii of the bar ends (the bar may be shorter or longer than the zone)
        if from_inside:
            rebar_inner_radius = start_radius
            rebar_outer_radius = start_radius + rebar_length
        else:
            rebar_inner_radius = end_radius - rebar_length
            rebar_outer_radius = end_radius

        # Angular cover: the cover is respected on both zone edges at the inner end of the bars
        if rebar_inner_radius <= concrete_cover:
            raise ValueError("The bar inner radius must be greater than the concrete cover.")
        cover_angle = math.asin(concrete_cover / rebar_inner_radius)

        step = self.get_radial_step(
            mode= rebar_placement_mode,
            opening= zone_angle - 2 * cover_angle,  # usable opening of a full zone
            bar_count= rebar_placement_count,
            step_deg= rebar_placement_angle,
            spacing= rebar_placement_spacing,
            start_radius= rebar_inner_radius,
            end_radius= rebar_outer_radius
            )

        shape_props = ReinforcementShapeProperties.rebar(
            diameter= rebar_diam,
            bending_roller= 4,
            steel_grade= -1,
            concrete_grade= -1,
            bending_shape_type= Reinforcement.BendingShapeType.LongitudinalBar
            )

        # Rotation axis of the rotational placement: vertical axis through the center
        rotation_axis = Geometry.Line3D(Geometry.Point3D(), Geometry.Point3D(0, 0, 1))

        # Anchor radius; an outer-anchored bar points inward
        anchor_radius = start_radius if from_inside else end_radius
        direction = 1 if from_inside else -1

        # Distance along a zone edge so that the anchor point lies on the anchor radius
        edge_t_start = math.sqrt(anchor_radius ** 2 - concrete_cover ** 2)

        def create_reference_shape(local_y: float,
                                   x_start: float) -> Reinforcement.BendingShape:
            """ Create a straight bar along the local X axis, with its hook rotation applied.

            The shape is built once and copied for each bar. The cover is 0
            (the radii already include it) and the elevation is added later.

            Args:
                local_y: local Y position of the bar axis (0 for a radial bar)
                x_start: local X position of the anchor point
            """
            rebar_start = Geometry.Point2D(x_start, local_y)
            rebar_end = Geometry.Point2D(x_start + direction * rebar_length, local_y)

            shape_builder = Reinforcement.ReinforcementShapeBuilder()
            shape_builder.AddSides(BarShapeSideDataList([0, (rebar_start, rebar_end, 0), 0]))

            if has_start_hook:
                shape_builder.SetHookStart(
                    length= start_hook_length,
                    angle= start_hook_angle,
                    type= Reinforcement.HookType.eAnchorage
                    )

            if has_end_hook:
                shape_builder.SetHookEnd(
                    length= end_hook_length,
                    angle= end_hook_angle,
                    type= Reinforcement.HookType.eAnchorage
                    )

            shape = shape_builder.CreateShape(shape_props)

            # Hook rotation around the bar axis (done once, in the local frame)
            hook_matrix = Geometry.Matrix3D()
            hook_matrix.Rotation(
                Geometry.Line3D(rebar_start.To3D, rebar_end.To3D),
                Geometry.Angle.FromDeg(hook_rotation)
                )
            shape.Transform(hook_matrix)

            return shape

        # Reference shapes: radial bar, bar along the start edge (+1), bar along the end edge (-1)
        radial_reference = create_reference_shape(0.0, anchor_radius)
        edge_references = {
            +1: create_reference_shape(+concrete_cover, edge_t_start),
            -1: create_reference_shape(-concrete_cover, edge_t_start)
            }

        def place_shape(reference: Reinforcement.BendingShape,
                        angle_deg: float) -> Reinforcement.BendingShape:
            """ Copy a reference shape, rotate it around Z by the given angle and lift it to the elevation.
            """
            shape = Reinforcement.BendingShape(reference)

            shape_matrix = Geometry.Matrix3D()
            shape_matrix.Rotation(rotation_axis, Geometry.Angle.FromDeg(angle_deg))
            shape_matrix.Translate(Geometry.Vector3D(0, 0, z_offset))
            shape.Transform(shape_matrix)

            return shape

        def create_radial_shape(radial_angle_deg: float) -> Reinforcement.BendingShape:
            """ Create a bar whose axis lies on the radial line at the given angle.
            """
            return place_shape(radial_reference, radial_angle_deg)

        def create_edge_shape(edge_angle_deg: float,
                              side:           int) -> Reinforcement.BendingShape:
            """ Create a bar parallel to a zone edge, at a constant cover from it.


            Args:
                edge_angle_deg: direction of the zone edge in degrees
                side:           +1 for the start edge (zone inside is counter-clockwise),
                                -1 for the end edge (zone inside is clockwise)
            """
            return place_shape(edge_references[side], edge_angle_deg)

        def create_single_placement(shape: Reinforcement.BendingShape) -> Reinforcement.BarPlacement:
            """ Create a placement of one bar.
            """
            return Reinforcement.BarPlacement(
                positionNumber= 1,
                barCount= 1,
                distVec= Geometry.Vector3D(),
                startPnt= Geometry.Point3D(),
                endPnt= Geometry.Point3D(),
                bendingShape= shape
                )

        def create_height_placement(shape: Reinforcement.BendingShape) -> Reinforcement.BarPlacement:
            """ Create the linear placement of one bar over the distribution height.
            """
            if distrib_type == 0:
                return LinearBarPlacementBuilder.create_linear_bar_placement_from_to_by_count(
                    position= 1,
                    shape= shape,
                    from_point= Geometry.Point3D(),
                    to_point= Geometry.Point3D(0, 0, distrib_height),
                    concrete_cover_left= concrete_cover,
                    concrete_cover_right= concrete_cover,
                    bar_count= distrib_count
                    )

            return LinearBarPlacementBuilder.create_linear_bar_placement_from_to_by_dist(
                position= 1,
                shape= shape,
                from_point= Geometry.Point3D(),
                to_point= Geometry.Point3D(0, 0, distrib_height),
                concrete_cover_left= concrete_cover,
                concrete_cover_right= concrete_cover,
                bar_distance= distrib_spacing
                )

        placements = []

        for start, extent in zones:

            usable_extent = extent - 2 * cover_angle
            if usable_extent < 0:
                continue  # zone too narrow to hold a bar with its cover

            offset, bar_count = self.get_radial_bar_layout(
                extent= usable_extent,
                step= step,
                placement_from= self.build_ele.RadialPlacementFrom.value
                )

            # Direction of the zone edges and of the first bar in degrees
            start_edge_deg = global_rotation + math.degrees(start)
            end_edge_deg = global_rotation + math.degrees(start + extent)
            first_angle_deg = global_rotation + math.degrees(start + cover_angle + offset)

            # A bar lying on the cover limit becomes a bar parallel to the zone edge
            remaining_end = usable_extent - offset - (bar_count - 1) * step
            has_start_edge = bar_count >= 2 and offset <= TOLERANCE
            has_end_edge = bar_count >= 2 and remaining_end <= TOLERANCE

            if has_distribution:

                # One linear placement per rebar
                for bar_idx in range(bar_count):

                    if bar_idx == 0 and has_start_edge:
                        shape = create_edge_shape(start_edge_deg, +1)
                    elif bar_idx == bar_count - 1 and has_end_edge:
                        shape = create_edge_shape(end_edge_deg, -1)
                    else:
                        shape = create_radial_shape(first_angle_deg + math.degrees(bar_idx * step))

                    placement = create_height_placement(shape)
                    placement.SetCommonProperties(self.reinf_prop)
                    placements.append(placement)

                continue

            # Edge rebars: one placement each
            if has_start_edge:
                placement = create_single_placement(create_edge_shape(start_edge_deg, +1))
                placement.SetCommonProperties(self.reinf_prop)
                placements.append(placement)

            if has_end_edge:
                placement = create_single_placement(create_edge_shape(end_edge_deg, -1))
                placement.SetCommonProperties(self.reinf_prop)
                placements.append(placement)

            # Radial rebars between the edge rebars: one rotational placement
            first_radial = 1 if has_start_edge else 0
            last_radial = bar_count - 2 if has_end_edge else bar_count - 1
            radial_count = last_radial - first_radial + 1

            if radial_count > 0:
                placement = Reinforcement.BarPlacement(
                    positionNumber= 1,
                    barCount= radial_count,
                    rotationAxis= rotation_axis,
                    # Angle between two consecutive bars, not the total angle
                    rotationAngle= Geometry.Angle(step),
                    bendingShape= create_radial_shape(first_angle_deg + math.degrees(first_radial * step))
                    )
                placement.SetCommonProperties(self.reinf_prop)
                placements.append(placement)

        return placements


    def get_radial_opening(self,
                           mode:         int,
                           angle_deg:    float,
                           outer_length: float,
                           inner_length: float,
                           outer_radius: float,
                           inner_radius: float) -> float:
        """ Get the opening angle of a radial zone.

        Args:
            mode:         0 => angle | 1 => outer arc length | 2 => inner arc length
            angle_deg:    opening angle in degrees (mode 0)
            outer_length: outer construction arc length (mode 1)
            inner_length: inner construction arc length (mode 2)
            outer_radius: outer construction radius
            inner_radius: inner construction radius

        Returns:
            opening angle in radians, limited to a full circle

        Raises:
            ValueError: if the input values give no valid opening angle
        """
        match mode:
            case 0:
                opening = float(Geometry.Angle.FromDeg(angle_deg))
            case 1:
                opening = outer_length / outer_radius
            case 2:
                opening = inner_length / inner_radius
            case _:
                raise ValueError(f"Invalid radial opening mode: {mode}")

        return min(opening, float(Geometry.Angle.FromDeg(360)))


    def get_radial_step(self,
                        mode:         int,
                        opening:      float,
                        bar_count:    int,
                        step_deg:     float,
                        spacing:      float,
                        start_radius: float,
                        end_radius:   float) -> float:
        """ Get the angular step between two radial bars of a full zone.

        The spacing is measured perpendicular to the bar, so the angular step
        is ``asin(spacing / radius)``.

        Args:
            mode:         0 => count | 1 => angle | 2 => interior spacing | 3 => exterior spacing
            opening:      opening angle of a full zone (radians)
            bar_count:    number of bars (mode 0, at least 2)
            step_deg:     angular step in degrees (mode 1)
            spacing:      perpendicular spacing (modes 2 and 3)
            start_radius: reference radius of the interior spacing
            end_radius:   reference radius of the exterior spacing

        Returns:
            angular step in radians

        Raises:
            ValueError: if the input values give no valid step
        """
        match mode:
            case 0:
                step = opening / (bar_count - 1)
            case 1:
                step = float(Geometry.Angle.FromDeg(step_deg))
            case 2 | 3:
                radius = start_radius if mode == 2 else end_radius
                ratio = spacing / radius
                if not 0 < ratio < 1:
                    raise ValueError("The radial spacing must be greater than zero and smaller than the radius.")
                step = math.asin(ratio)
            case _:
                raise ValueError(f"Invalid radial type: {mode}")

        if step <= TOLERANCE:
            raise ValueError("The radial angular step must be greater than zero.")

        return step


    def get_radial_bar_layout(self,
                              extent:         float,
                              step:           float,
                              placement_from: int) -> tuple[float, int]:
        """ Get the first bar offset and the bar count for a zone extent.

        The remaining angle is distributed according to the placement side.

        Args:
            extent:         angular extent of the zone (radians)
            step:           angular step between two bars (radians)
            placement_from: 0 => left | 1 => middle | 2 => right

        Returns:
            offset of the first bar from the zone start (radians), bar count
        """
        bar_count = int(extent / step + TOLERANCE) + 1
        remaining = max(0.0, extent - (bar_count - 1) * step)

        match placement_from:
            case 0:
                offset = remaining
            case 1:
                offset = remaining / 2
            case _:
                offset = 0.0

        return offset, bar_count


    def optimize_geometry(self) -> None:
        """ Align the construction circle opposite to the distribution start with the rebars.

        Radial rebars: the circle follows the bar tips.
        Circular rebars: the circle follows the last rebar of the spacing pattern.
        The concrete cover is kept on both sides of the rebars.
        """
        concrete_cover = self.build_ele.ReinfConcreteCover.value
        from_inside = not self.build_ele.DistributionDirection.value

        # Distance covered by the rebars between the first and the last radius
        if self.build_ele.RadialRebarCheckBox.value:
            rebar_span = self.build_ele.RadialBarLength.value

        elif self.build_ele.CircularRebarCheckBox.value:
            spacings = self.parse_spacing_expression(self.build_ele.CircularBarSpacing.value)

            if len(spacings) > 1:
                # The pattern is applied once: the span is its full length
                rebar_span = sum(spacings)
            else:
                # The single spacing is repeated up to the current limit
                rebar_span = (len(self.get_radii()) - 1) * spacings[0]

        else:
            return

        total_span = rebar_span + 2 * concrete_cover

        if from_inside:
            inner_radius = self.build_ele.InnerRadius.value

            # Same lower limit as the OuterRadius parameter in the .pyp
            self.build_ele.OuterRadius.value = max(inner_radius + total_span, inner_radius + 100)
        else:
            new_inner_radius = self.build_ele.OuterRadius.value - total_span

            # Same lower limit as the InnerRadius parameter in the .pyp
            if new_inner_radius >= 100:
                self.build_ele.InnerRadius.value = new_inner_radius


    @staticmethod
    def get_z_angle(matrix3d: Geometry.Matrix3D) -> float:
        """ Extract the Z rotation angle from a Matrix3D.

        Args:
            matrix3d: matrix to read (row-vector convention)

        Returns:
            angle in degrees, in [0, 360[
        """
        vec_x = matrix3d.GetVectorX()

        return round(math.degrees(math.atan2(vec_x.Y, vec_x.X)), 2) % 360
