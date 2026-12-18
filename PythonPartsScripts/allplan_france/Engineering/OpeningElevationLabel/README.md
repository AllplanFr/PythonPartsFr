# OpeningElevationLabel | ALLPLAN FRANCE PythonParts Collection

`OpeningElevationLabel` is a PythonPart for ALLPLAN that creates associative sill labels for doors and windows, showing the bottom elevation of each opening next to the wall.

## What this asset does

- Creates one label per selected door or window layer in the active drawing file.
- Displays the bottom elevation of the opening, either relative to the document reference plane or absolute.
- Optionally adds the project's vertical offset to absolute elevations.
- Uses separate prefixes for doors and windows, a unit in metres, centimetres or millimetres, an optional sign and a configurable number of decimals.
- Places the label at the centre of the opening, on the left or right side of the wall, at an adjustable distance from the wall edge.
- Keeps the label connected to the opening: moving or modifying the opening updates the label, and deleting the opening deletes the label.
- Keeps a manual displacement of the label when it is recalculated.
- Provides English and French palette labels.

Curved walls are not supported yet: no label is created for an opening in a wall whose axis is an arc.

## Where to find it

After installation, the asset is available in the ALLPLAN Library under:

`Office` → `ALLPLAN FRANCE` → `Engineering` → `Opening elevation label`

In the French interface, the `Engineering` folder is displayed as `Ingénierie`, and the asset is named `Annotation allège / seuil`.

## How to use it

1. Open the ALLPLAN Library.
2. Navigate to `Office` → `ALLPLAN FRANCE` → `Engineering`.
3. Start `Opening elevation label`.
4. Set the display and format options in the PythonPart property palette.
5. Select the door or window layers to annotate in the active drawing file and complete the selection.
6. The tool creates one associated label per selected opening.
7. Modify an existing label to adjust its options. Move it to offset it manually while keeping its opening connection.

## Parameters

| Section | Parameter | Type | Description | Default |
|---------|-----------|------|-------------|---------|
| Annotation / Display | Elevation type (`ElevationMode`) | String combo box | `Relative` uses the elevation relative to the document reference plane. `Absolute` uses the absolute elevation. | `Relative` |
| Annotation / Display | Georeferencing (`GeorefPointOffset`) | Checkbox | Adds the Z component of the project offset to absolute elevations. Does not move the geometry. | Disabled |
| Annotation / Display | Altimetry (`GeorefZOffset`) | Read-only length | Displays the Z component of the project offset. Visible when georeferencing is enabled. | Current project offset Z |
| Annotation / Display | Doors (`AnnotateDoors`) | Checkbox | Annotates the selected doors. Visible at creation only. | Enabled |
| Annotation / Display | Door prefix (`PrefixDoor`) | String | Text placed before the elevation of a door. | `Seuil` |
| Annotation / Display | Windows (`AnnotateWindows`) | Checkbox | Annotates the selected windows. Visible at creation only. | Enabled |
| Annotation / Display | Window prefix (`PrefixWindow`) | String | Text placed before the elevation of a window. | `All.` |
| Annotation / Display | Value unit (`ValueUnit`) | String combo box | Unit of the displayed value: `m`, `cm` or `mm`. | `m` |
| Annotation / Display | Show sign (`ShowSign`) | Checkbox | Displays `+` in front of positive values. | Enabled |
| Annotation / Display | Side of wall (`Side`) | Radio button group | `Up`: left edge of the wall axis, text above the anchor. `Down`: right edge, text below the anchor. The side depends on the direction of the wall axis, not on the screen. | `Down` |
| Annotation / Display | Label offset (`LabelOffset`) | Integer slider | Distance between the wall edge and the text anchor, from -2000 to 2000 mm. | 100 |
| Options / Format | Font (`TextFontId`) | Font | Font of the label. | 21 |
| Options / Format | Emphasis (`TextFontEmphasis`) | Font emphasis | Font style, depending on the selected font. | 0 |
| Options / Format | Text height (`TextHeight`) | Length | Text height, from 0.5 to 50. | 2 |
| Options / Format | Decimal places (`DecimalCount`) | Integer combo box | Number of decimals, from 0 to 4. | 2 |
| Options / Format | Common properties (`ComProps`) | Common properties | Drawing properties of the label. | Layer `3746` |

The palette also contains hidden parameters used by the script: `SourceElementHash`, `OpeningIfcId`, `WallUUID`, `OffsetX`, `OffsetY`, `WallAngle`, `SkipMove`, `InputPoint` and `TimeStamp`.

## How it works

The tool filters the selection to door and window layers in the active drawing file. Each selected layer is resolved to its parent opening, and each opening is processed only once per session.

### Label position

The label is defined in the local frame of the wall reference line: X runs along the wall and Y is perpendicular to it. The reference line can lie anywhere between the two edges of the wall.

- The X position is the centre of the opening along the reference line.
- The wall edges are read from the footprint of the wall layers, without opening cut-outs, as the signed perpendicular distances to the reference line.
- The Y position is the left or right edge, shifted by the label offset.
- The PythonPart placement is a matrix: local displacement, rotation by the angle of the wall axis, then translation to the start point of the axis. The text itself stays at the local origin.

The wall context (axis, edges, geometry) is computed once per wall and recomputed at every modification.

### Elevation

The elevation is read from the plane references of the opening: the bottom elevation for `Relative`, the absolute bottom elevation for `Absolute`. When georeferencing is enabled, the Z component of the project offset is added to the absolute value. The label has the form `prefix sign value`, for example `All. +0.40`.

### Association and modification

The label is connected to two elements through a PythonPart association:

- the selected door or window layer;
- the bearing layer of the wall, which is its thickest layer. A change of length of the wall is detected through this layer.

Moving an opening recreates it with a new UUID and a new Ifc ID, while the Ifc ID of its layers is preserved. The Ifc ID of the selected layer (attribute `683`) and the UUID of the total wall are stored in the PythonPart. When the observed opening is lost, the tool climbs back to the total wall, searches its child elements for the layer with the stored Ifc ID, and forces the association to the new opening. If no such layer exists any more, the PythonPart is deleted.

### Manual displacement

A manual move of the label is converted into the wall frame, using the stored angle of the axis, and accumulated in `OffsetX` and `OffsetY`. The offset is applied at every recalculation. When moving an opening also triggers a move event on the label, the `SkipMove` parameter makes the tool ignore that second event so that no unwanted offset is added.

### Source change detection

A hash of the geometry of the wall layers is stored in `SourceElementHash`. A change of the wall updates the label. The openings are not part of the hash, because the model geometry of the layers already includes their cut-outs.

## Requirements

- ALLPLAN 2026 or newer.
- The Python environment embedded in the target ALLPLAN installation.
- Straight walls (axis defined by a line) with door or window openings in the active drawing file.
- The package modules, the `.pyp` palette and the corresponding language files installed together.

## Any Issues?

If you have identified any issues, please [open an issue](https://github.com/AllplanFr/PythonPartsFr/issues).
