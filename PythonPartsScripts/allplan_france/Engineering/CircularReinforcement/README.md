# CircularReinforcement | ALLPLAN FRANCE PythonParts Collection

`CircularReinforcement` is a PythonPart for ALLPLAN that generates parametric circular **and radial** reinforcement directly as native reinforcement elements.

It works within an annular zone defined by inner and outer radii, with a global rotation and a bottom plane reference. Two reinforcement types can be generated: curved (circular) bars and radial bars. An optional height placement creates several layers of reinforcement.

No conversion from drawing geometry to reinforcement is required.

## What this asset does

- Defines the reinforcement zone using inner and outer radii, a global rotation and a bottom plane reference.
- Generates native **circular** reinforcement (curved bars) when `Circular` is enabled.
- Generates native **radial** reinforcement when `Radial` is enabled.
- Circular reinforcement provides two geometric arrangements, Form A and Form B (see below).
- Radial reinforcement can be defined by count, angle, interior spacing or exterior spacing, with optional hooks at the start and/or end of each bar.
- Supports zones with an angular gap between them (`Number of zones`, `Angular gap between zones`).
- Positions bars from inside to outside or from outside to inside.
- Supports constant radial spacing or a sequence of spacings (circular reinforcement).
- Optionally distributes the reinforcement over the height, by count or spacing.
- Offers an `Optimize geometry` button and displays the outer and inner arc lengths.
- Provides separate drawing properties for the reference geometry and the reinforcement, and optional text with font settings.
- Supports English and French palette labels.

The tool generates reinforcement geometry from the supplied parameters. It does not perform structural design or verify compliance with reinforcement design rules.

## Where to find it

After installation, the asset is available in the ALLPLAN Library under:

`Office` → `ALLPLAN FRANCE` → `Engineering` → `Circular Reinforcement`

In the French interface, the `Engineering` folder is displayed as `Ingénierie`, and the asset is named `Armatures circulaires`.

## How to use it

1. Open the ALLPLAN Library.
2. Navigate to `Office` → `ALLPLAN FRANCE` → `Engineering`.
3. Start `Circular Reinforcement`.
4. On the `Global` page, enter a zone name, then define the inner radius, outer radius, rotation and bottom plane reference.
5. In the `Reinforcement` section, enable `Circular` or `Radial`. The matching page (`Circular Reinforcement` or `Radial Reinforcement`) then appears.
6. Set the concrete cover, bar diameter and bar length on that page.
7. Circular: select Form A or Form B, the distribution direction and the bar spacing. Radial: choose the placement mode (count, angle, interior or exterior spacing), the hooks and the zones.
8. If required, enable `Height placement` and configure its count or spacing and height.
9. Set the text and drawing properties on the `Options` page.
10. Confirm the placement in the drawing.
11. Check the generated reinforcement against the project requirements.

## Palette pages and parameters

Parameter names are those of the `.pyp` palette. Default values are those defined in the palette.

### Global

| Section | Parameter | Description | Default |
|---------|-----------|-------------|---------|
| Name | Name (`ZoneName`) | Designation stored on the PythonPart using attribute `507`. | `ZONE` |
| Geometry | Optimize geometry (`OptimizeGeometryButton`) | Button, enabled when `Circular` or `Radial` is checked. | — |
| Geometry | Inner radius (`InnerRadius`) | Inner radius of the reference zone. Minimum 100 mm. | 5000 mm |
| Geometry | Outer radius (`OuterRadius`) | Outer radius of the reference zone. Minimum: inner radius + 100 mm. | 20000 mm |
| Geometry | Rotation from (`RotationFrom`) | Reference side for the rotation: Left, Middle or Right. | Right |
| Geometry | Global rotation (`Rotation`) | Rotation of the reference geometry and reinforcement about the vertical axis. | 45° |
| Geometry | Bottom plane (`BottomPlane`) | Plane reference used to determine the base elevation of the bars. | Plane reference control |
| Geometry | Outer arc length (`OuterArcLength`) | Read-only value (field disabled). | 0 |
| Geometry | Inner arc length (`InnerArcLength`) | Read-only value (field disabled). | 0 |
| Geometry | Angle (`MaxAngle`) | Angle, 1° to 360°. Enabled when `Radial` is checked. | 45° |
| Reinforcement | Circular (`CircularRebarCheckBox`) | Enables circular reinforcement and shows its page. | Disabled |
| Reinforcement | Radial (`RadialRebarCheckBox`) | Enables radial reinforcement and shows its page. | Disabled |

### Radial Reinforcement (visible when `Radial` is checked)

| Parameter | Description | Default |
|-----------|-------------|---------|
| Radial placement from (`RadialPlacementFrom`) | Left, Middle or Right. Enabled when the placement mode is not `Count`. | Right |
| By (`RadialTypeRadioGroup`) | Placement mode: Count, Angle, Interior spacing or Exterior spacing. | Angle |
| Bar count (`RadialBarCount`) | Used with `Count`. Minimum 2. | 2 |
| Bar angle (`RadialBarAngle`) | Used with `Angle`. Minimum 0.1°. | 1° |
| Bar spacing (`RadialBarSpacing`) | Used with interior or exterior spacing. Minimum 50 mm. | 200 mm |
| Concrete cover (`ReinfConcreteCover`) | Concrete cover. | 30 mm |
| Bar diameter (`RadialBarDiameter`) | Diameter of the radial bars. | 16 mm |
| Bar length (`RadialBarLength`) | Bar length. Minimum 150 mm. | 12000 mm |
| Hook rotation (`HookRotMinus`, `HookRotPlus`) | Buttons rotating the hooks. Enabled when a start or end hook is active. | — |
| Hook at start? (`RadialHasStartHook`) | Enables the start hook. | Disabled |
| Hook angle at start (`RadialStartHookAngle`) | 90, −90, 135, −135, 150, −150, 180 or −180°. | 135° |
| Hook length at start (`RadialStartHookLength`) | Length of the start hook. | 0 |
| Hook at end? (`RadialHasEndHook`) | Enables the end hook. | Disabled |
| Hook angle at end (`RadialEndHookAngle`) | Same choices as the start hook angle. | 135° |
| Hook length at end (`RadialEndHookLength`) | Length of the end hook. | 0 |
| Number of zones (`ZoneCount`) | Number of zones, with `−` / `+` buttons. Minimum 1. | 1 |
| Angular gap between zones (`ZoneGap`) | 0° to 180°. | 0.5° |
| Direction (`DistributionDirection`) | From inside to outside or from outside to inside. | From inside to outside |

### Circular Reinforcement (visible when `Circular` is checked)

| Parameter | Description | Default |
|-----------|-------------|---------|
| Concrete cover (`ReinfConcreteCover`) | Offset applied at the radial boundaries. | 30 mm |
| Bar diameter (`CircularBarDiameter`) | Diameter of the curved bars. | 16 mm |
| Bar length (`CircularMaxBarLength`) | Maximum bar length. Minimum 150 mm. | 12000 mm |
| Form (`FormRadioGroup`) | Form A (equal arc lengths) or Form B (common angle), with an illustration for each. | A |
| Number of zones (`ZoneCount`) | Form B only. Minimum 1. | 1 |
| Angular gap between zones (`ZoneGap`) | Form B only, 0° to 180°. | 0.5° |
| Direction (`DistributionDirection`) | From inside to outside or from outside to inside. | From inside to outside |
| Bar spacing (`CircularBarSpacing`) | Radial spacing expression, in millimetres (the info icon shows the syntax). | `250` |

### Height placement (visible when `Circular` or `Radial` is checked)

| Parameter | Description | Default |
|-----------|-------------|---------|
| Enable height placement (`DistributionCheckBox`) | Enables placement over the height. | Disabled |
| By (`DistribTypeRadioGroup`) | Count or Spacing. | Spacing |
| Count (`DistribCount`) | Number of bars when using count mode. Minimum 1. | 5 |
| Spacing (`DistribSpacing`) | Vertical spacing when using spacing mode. Minimum 50 mm. | 250 mm |
| Distribution height (`DistribHeight`) | Height of the distribution. Minimum 100 mm. | 1000 mm |

### Options

| Section | Parameter | Description | Default |
|---------|-----------|-------------|---------|
| Text | Show text? (`ShowTextCheckBox`) | Shows or hides the text. | Enabled |
| Text | Font ID (`FontId`) | Font of the text. | 21 |
| Text | Font height (`FontHeight`) | Text height, 1 to 100. | 10 |
| Format | PythonPart (`CommonProp`) | Drawing properties of the reference geometry. | Construction lines enabled |
| Format | Reinforcement (`ReinfProp`) | Drawing properties applied to the reinforcement placements. | Layer `3864` |

The numerical length defaults above are expressed in ALLPLAN's internal millimetres. Palette display follows the applicable unit settings.

## How it works

### Reference geometry

The PythonPart creates a 2D reference representation containing:

- The inner circle.
- The outer circle.
- A radial reference line.

The global rotation applies to this representation and to the generated reinforcement.

### Radial positioning of circular bars

The reinforcement radii are calculated between:

- Inner radius + concrete cover.
- Outer radius − concrete cover.

The first radius is placed at the selected starting boundary. Further radii are generated by applying the spacing expression in the selected direction. The spacing expression controls the radial distance between successive bars, not the distance along their arcs.

### Form A — Equal arc lengths

Each bar angle is calculated independently from its radius and the specified bar length. All bars share the same target arc length, while their end angles differ.

### Form B — Common angle

A single angle is calculated from the outermost reinforcement radius and the specified bar length. All bars share this angle. The outermost bar has the specified target arc length, while bars at smaller radii are shorter.

### Radial spacing expressions

Enter radial spacings in millimetres.

```text
250
```

Repeats a spacing of 250 mm until the next radius would exceed the reinforcement zone.

```text
150 ; 3*250 ; 500
```

Applies one spacing of 150 mm, then three of 250 mm, then one of 500 mm. The sequence is applied once and stops earlier if the next radius would exceed the zone. All spacing values must be strictly positive. Repetition counts must be positive integers.

### Elevation and height placement

The bottom plane reference determines the base elevation of the bar shapes. When height placement is disabled, the tool creates one bar at each generated position. When enabled, each shape is distributed along the vertical axis by count or by spacing over the distribution height.

### Native reinforcement

For each generated bar, the tool creates a reinforcement shape and a native reinforcement placement, included in the resulting PythonPart together with the 2D reference geometry. No separate conversion step is required.

### Modification

Modify the PythonPart to update its parameters. The inner and outer radius handles provide direct control over the reference zone boundaries.

## Translations

The palette texts are stored in `CircularReinforcement_eng.xml` and `CircularReinforcement_fra.xml` (referenced by `<LanguageFile>` in the `.pyp`).

TextIds follow a fixed convention:

| Range | Content |
|-------|---------|
| `1001` | Script title |
| `x001` | Title of page `x` (`2001` Global, `3001` Radial, `4001` Circular, `5001` Height placement, `6001` Options) |
| `x002`… | Fields of page `x`, in palette order, including expanders, rows and list values |

Each field has its own TextId, even when the text is identical to another field. The hidden page has no TextId. Symbol-only labels (`?`, `🌐`, a blank label) are not translated.

## Requirements

- ALLPLAN 2026 or newer, as enforced by the package version check.
- The Python environment embedded in the target ALLPLAN installation.
- The Python package modules, `.pyp` palette, language files and referenced palette images installed together.

## Limitations and checks

- The tool creates reinforcement geometry; it does not calculate required reinforcement areas.
- Bar length is used as a geometric arc-length input, not as a verified fabrication or cutting length.
- Radial spacing and height spacing are separate settings.
- A spacing sequence is applied once; it is not automatically repeated to fill the remaining radial zone.
- Check the generated geometry, bar properties, concrete cover and placements before using the result in production documents.

## Any Issues?

If you have identified any issues, please [open an issue](https://github.com/AllplanFr/PythonPartsFr/issues).
