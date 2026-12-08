<?xml version="1.0" encoding="UTF-8"?>

<Element xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:noNamespaceSchemaLocation="https://pythonparts.allplan.com/2027/schemas/PythonPart.xsd">

    <LanguageFile>CircularReinforcement</LanguageFile>

    <Script>
        <Name>allplan_france\Engineering\CircularReinforcement\__init__.py</Name>
        <Title>Circular Reinforcement</Title>
        <TextId>1001</TextId>
        <ReadLastInput>True</ReadLastInput>
        <MoveEvent>True</MoveEvent>
        <AttributeEvent>True</AttributeEvent>
        <Uuid>f3a579dc-c912-4fd7-a606-7a6212e3f6d5</Uuid>
        <Version>4.0</Version>
    </Script>

    <Constants>
        <Constant>
            <Name>MINUS_COUNT</Name>
            <Value>1001</Value>
            <ValueType>Integer</ValueType>
        </Constant>
        <Constant>
            <Name>PLUS_COUNT</Name>
            <Value>1002</Value>
            <ValueType>Integer</ValueType>
        </Constant>
        <Constant>
            <Name>OPTIMIZE_GEOMETRY</Name>
            <Value>1003</Value>
            <ValueType>Integer</ValueType>
        </Constant>
        <Constant>
            <Name>HOOK_ROT_MINUS</Name>
            <Value>1004</Value>
            <ValueType>Integer</ValueType>
        </Constant>
        <Constant>
            <Name>HOOK_ROT_PLUS</Name>
            <Value>1005</Value>
            <ValueType>Integer</ValueType>
        </Constant>
        <Constant>
            <Name>README</Name>
            <Value>9999</Value>
            <ValueType>Integer</ValueType>
        </Constant>
    </Constants>

    <Page>

        <Name>GlobalPage</Name>
        <Text>Global</Text>
        <TextId>2001</TextId>
        <Parameters>

            <Parameter>
                <Name>ReadMeButtonRow</Name>
                <Text>🌐</Text>
                <ValueType>Row</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>Button</Name>
                        <Text>?</Text>
                        <EventId>README</EventId>
                        <ValueType>Button</ValueType>
                        <Value>https://github.com/AllplanFr/PythonPartsFr/blob/main/PythonPartsScripts/allplan_france/Engineering/CircularReinforcement/README.md</Value>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>NameExpander</Name>
                <Text>Name</Text>
                <TextId>2002</TextId>
                <ValueType>Expander</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>ZoneName</Name>
                        <Text>Name</Text>
                        <TextId>2003</TextId>
                        <Value>ZONE</Value>
                        <ValueType>Attribute</ValueType>
                        <AttributeId>507</AttributeId>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>GeometryExpander</Name>
                <Text>Geometry</Text>
                <TextId>2004</TextId>
                <ValueType>Expander</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>OptimizeGeometryRow</Name>
                        <Text>Optimize geometry</Text>
                        <TextId>2005</TextId>
                        <ValueType>Row</ValueType>
                        <Parameters>
                            <Parameter>
                                <Name>OptimizeGeometryButton</Name>
                                <Text>Optimize geometry</Text>
                                <TextId>2006</TextId>
                                <EventId>OPTIMIZE_GEOMETRY</EventId>
                                <Value>10417</Value>
                                <ValueType>PictureResourceButton</ValueType>
                                <Enable>RadialRebarCheckBox or CircularRebarCheckBox</Enable>
                            </Parameter>
                        </Parameters>
                    </Parameter>
                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>InnerRadius</Name>
                        <Text>Inner radius</Text>
                        <TextId>2007</TextId>
                        <Value>5000.</Value>
                        <ValueType>Length</ValueType>
                        <MinValue>100</MinValue>
                    </Parameter>
                    <Parameter>
                        <Name>OuterRadius</Name>
                        <Text>Outer radius</Text>
                        <TextId>2008</TextId>
                        <Value>20000.</Value>
                        <ValueType>Length</ValueType>
                        <MinValue>InnerRadius + 100</MinValue>
                    </Parameter>
                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>RotationFrom</Name>
                        <Text>Rotation from</Text>
                        <TextId>2009</TextId>
                        <Value>2</Value>
                        <ValueList>0|1|2</ValueList>
                        <ValueTextList>Left|Middle|Right</ValueTextList>
                        <ValueTextIdList>2010|2011|2012</ValueTextIdList>
                        <ValueList2>19899|19901|19903</ValueList2>
                        <ValueType>PictureResourceButtonList</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>Rotation</Name>
                        <Text>Global rotation</Text>
                        <TextId>2013</TextId>
                        <Value>45</Value>
                        <ValueType>Angle</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>BottomPlane</Name>
                        <Text>Bottom plane</Text>
                        <TextId>2014</TextId>
                        <Value />
                        <ValueType>PlaneReferences</ValueType>
                        <ValueDialog>BottomPlaneReferences</ValueDialog>
                    </Parameter>
                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>OuterArcLength</Name>
                        <Text>Outer arc length</Text>
                        <TextId>2015</TextId>
                        <Value>0.</Value>
                        <ValueType>Length</ValueType>
                        <Enable>False</Enable>
                    </Parameter>
                    <Parameter>
                        <Name>InnerArcLength</Name>
                        <Text>Inner arc length</Text>
                        <TextId>2016</TextId>
                        <Value>0.</Value>
                        <ValueType>Length</ValueType>
                        <Enable>False</Enable>
                    </Parameter>
                    <Parameter>
                        <Name>MaxAngle</Name>
                        <Text>Angle</Text>
                        <TextId>2017</TextId>
                        <Value>45.</Value>
                        <MinValue>1</MinValue>
                        <MaxValue>360</MaxValue>
                        <ValueType>Angle</ValueType>
                        <Enable>RadialRebarCheckBox</Enable>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>ReinforcementExpander</Name>
                <Text>Reinforcement</Text>
                <TextId>2018</TextId>
                <ValueType>Expander</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>CircularRebarCheckBox</Name>
                        <Text>Circular</Text>
                        <TextId>2019</TextId>
                        <Value>False</Value>
                        <ValueType>CheckBox</ValueType>
                        <Constraint>RadialRebarCheckBox</Constraint>
                    </Parameter>
                    <Parameter>
                        <Name>RadialRebarCheckBox</Name>
                        <Text>Radial</Text>
                        <TextId>2020</TextId>
                        <Value>False</Value>
                        <ValueType>CheckBox</ValueType>
                        <Constraint>CircularRebarCheckBox</Constraint>
                    </Parameter>
                </Parameters>
            </Parameter>

        </Parameters>

    </Page>

    <Page>

        <Name>RadialReinforcementPage</Name>
        <Text>Radial Reinforcement</Text>
        <TextId>3001</TextId>
        <Visible>RadialRebarCheckBox</Visible>
        <Parameters>

            <Parameter>
                <Name>RadialPlacementFrom</Name>
                <Text>Radial placement from</Text>
                <TextId>3002</TextId>
                <Value>2</Value>
                <ValueList>0|1|2</ValueList>
                <ValueTextList>Left|Middle|Right</ValueTextList>
                <ValueTextIdList>3003|3004|3005</ValueTextIdList>
                <ValueList2>19899|19901|19903</ValueList2>
                <ValueType>PictureResourceButtonList</ValueType>
                <Enable>RadialTypeRadioGroup != 0</Enable>
            </Parameter>

            <Parameter>
                <Name>Separator</Name>
                <ValueType>Separator</ValueType>
            </Parameter>

            <Parameter>
                <Name>RadialTypeRadioGroup</Name>
                <Text>By</Text>
                <TextId>3006</TextId>
                <Value>1</Value>
                <ValueType>RadioButtonGroup</ValueType>
                <Visible>RadialRebarCheckBox</Visible>
                <Parameters>
                    <Parameter>
                        <Name>RadialTypeValue0</Name>
                        <Text>Count</Text>
                        <TextId>3007</TextId>
                        <Value>0</Value>
                        <ValueType>RadioButton</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>RadialTypeValue1</Name>
                        <Text>Angle</Text>
                        <TextId>3008</TextId>
                        <Value>1</Value>
                        <ValueType>RadioButton</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>RadialTypeValue2</Name>
                        <Text>Interior spacing</Text>
                        <TextId>3009</TextId>
                        <Value>2</Value>
                        <ValueType>RadioButton</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>RadialTypeValue3</Name>
                        <Text>Exterior spacing</Text>
                        <TextId>3010</TextId>
                        <Value>3</Value>
                        <ValueType>RadioButton</ValueType>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>RadialBarCount</Name>
                <Text>Bar count</Text>
                <TextId>3011</TextId>
                <Value>2</Value>
                <MinValue>2</MinValue>
                <ValueType>Integer</ValueType>
                <Visible>RadialTypeRadioGroup == 0</Visible>
            </Parameter>

            <Parameter>
                <Name>RadialBarAngle</Name>
                <Text>Bar angle</Text>
                <TextId>3012</TextId>
                <Value>1</Value>
                <MinValue>0.1</MinValue>
                <ValueType>Angle</ValueType>
                <Visible>RadialTypeRadioGroup == 1</Visible>
            </Parameter>

            <Parameter>
                <Name>RadialBarSpacing</Name>
                <Text>Bar spacing</Text>
                <TextId>3013</TextId>
                <Value>200</Value>
                <MinValue>50</MinValue>
                <ValueType>Length</ValueType>
                <Visible>RadialTypeRadioGroup == 2 or RadialTypeRadioGroup == 3</Visible>
            </Parameter>

            <Parameter>
                <Name>Separator</Name>
                <ValueType>Separator</ValueType>
            </Parameter>

            <Parameter>
                <Name>ReinfConcreteCover</Name>
                <Text>Concrete cover</Text>
                <TextId>3014</TextId>
                <Value>30</Value>
                <ValueType>ReinfConcreteCover</ValueType>
            </Parameter>

            <Parameter>
                <Name>RadialBarDiameter</Name>
                <Text>Bar diameter</Text>
                <TextId>3015</TextId>
                <Value>16</Value>
                <ValueType>ReinfBarDiameter</ValueType>
            </Parameter>

            <Parameter>
                <Name>RadialBarLength</Name>
                <Text>Bar length</Text>
                <TextId>3016</TextId>
                <Value>12000.</Value>
                <MinValue>150.</MinValue>
                <ValueType>Length</ValueType>
            </Parameter>

            <Parameter>
                <Name>Separator</Name>
                <ValueType>Separator</ValueType>
            </Parameter>

            <Parameter>
                <Name>RadialHookRotationRow</Name>
                <Text>Hook rotation</Text>
                <TextId>3017</TextId>
                <ValueType>Row</ValueType>
                <Enable>RadialRebarCheckBox or CircularRebarCheckBox</Enable>
                <Parameters>
                    <Parameter>
                        <Name>HookRotMinus</Name>
                        <Text />
                        <EventId>HOOK_ROT_MINUS</EventId>
                        <Value>14065</Value>
                        <ValueType>PictureResourceButton</ValueType>
                        <Enable>RadialHasStartHook or RadialHasEndHook</Enable>
                    </Parameter>
                    <Parameter>
                        <Name>HookRotPlus</Name>
                        <Text />
                        <EventId>HOOK_ROT_PLUS</EventId>
                        <Value>14069</Value>
                        <ValueType>PictureResourceButton</ValueType>
                        <Enable>RadialHasStartHook or RadialHasEndHook</Enable>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>RadialHasStartHook</Name>
                <Text>Hook at start?</Text>
                <TextId>3018</TextId>
                <Value>False</Value>
                <ValueType>CheckBox</ValueType>
            </Parameter>

            <Parameter>
                <Name>RadialStartHookAngle</Name>
                <Text>Hook angle at start</Text>
                <TextId>3019</TextId>
                <Value>135</Value>
                <ValueList>90|-90|135|-135|150|-150|180|-180</ValueList>
                <ValueType>AngleComboBox</ValueType>
                <Visible>RadialHasStartHook</Visible>
            </Parameter>

            <Parameter>
                <Name>RadialStartHookLength</Name>
                <Text>Hook length at start</Text>
                <TextId>3020</TextId>
                <Value>0.</Value>
                <ValueType>Length</ValueType>
                <Visible>RadialHasStartHook</Visible>
            </Parameter>

            <Parameter>
                <Name>RadialHasEndHook</Name>
                <Text>Hook at end?</Text>
                <TextId>3021</TextId>
                <Value>False</Value>
                <ValueType>CheckBox</ValueType>
            </Parameter>

            <Parameter>
                <Name>RadialEndHookAngle</Name>
                <Text>Hook angle at end</Text>
                <TextId>3022</TextId>
                <Value>135</Value>
                <ValueList>90|-90|135|-135|150|-150|180|-180</ValueList>
                <ValueType>AngleComboBox</ValueType>
                <Visible>RadialHasEndHook</Visible>
            </Parameter>

            <Parameter>
                <Name>RadialEndHookLength</Name>
                <Text>Hook length at end</Text>
                <TextId>3023</TextId>
                <Value>0.</Value>
                <ValueType>Length</ValueType>
                <Visible>RadialHasEndHook</Visible>
            </Parameter>

            <Parameter>
                <Name>Separator</Name>
                <ValueType>Separator</ValueType>
            </Parameter>

            <Parameter>
                <Name>ZoneCountRow</Name>
                <Text>Zone count</Text>
                <TextId>3024</TextId>
                <ValueType>Row</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>MINUS_COUNT_BTN</Name>
                        <Text />
                        <EventId>MINUS_COUNT</EventId>
                        <Value>8520</Value>
                        <WidthInRow>10</WidthInRow>
                        <ValueType>PictureResourceButton</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>ZoneCount</Name>
                        <Text>Number of zones</Text>
                        <TextId>3025</TextId>
                        <Value>1</Value>
                        <MinValue>1</MinValue>
                        <ValueType>Integer</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>PLUS_COUNT_BTN</Name>
                        <Text />
                        <EventId>PLUS_COUNT</EventId>
                        <Value>8519</Value>
                        <WidthInRow>10</WidthInRow>
                        <ValueType>PictureResourceButton</ValueType>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>ZoneGap</Name>
                <Text>Angular gap between zones</Text>
                <TextId>3026</TextId>
                <Value>0.5</Value>
                <MinValue>0.</MinValue>
                <MaxValue>180.</MaxValue>
                <ValueType>Angle</ValueType>
            </Parameter>

            <Parameter>
                <Name>Separator</Name>
                <ValueType>Separator</ValueType>
            </Parameter>

            <Parameter>
                <Name>DistributionDirection</Name>
                <Text>Direction</Text>
                <TextId>3027</TextId>
                <Value>0</Value>
                <ValueList>0|1</ValueList>
                <ValueTextList>from inside to outside|from outside to inside</ValueTextList>
                <ValueTextIdList>3028|3029</ValueTextIdList>
                <ValueList2>12283|12285</ValueList2>
                <ValueType>PictureResourceButtonList</ValueType>
            </Parameter>

        </Parameters>

    </Page>

    <Page>

        <Name>CircularReinforcementPage</Name>
        <Text>Circular Reinforcement</Text>
        <TextId>4001</TextId>
        <Visible>CircularRebarCheckBox</Visible>
        <Parameters>

            <Parameter>
                <Name>ReinfConcreteCover</Name>
                <Text>Concrete cover</Text>
                <TextId>4002</TextId>
                <Value>30</Value>
                <ValueType>ReinfConcreteCover</ValueType>
            </Parameter>

            <Parameter>
                <Name>CircularBarDiameter</Name>
                <Text>Bar diameter</Text>
                <TextId>4003</TextId>
                <Value>16</Value>
                <ValueType>ReinfBarDiameter</ValueType>
            </Parameter>

            <Parameter>
                <Name>CircularMaxBarLength</Name>
                <Text>Bar length</Text>
                <TextId>4004</TextId>
                <Value>12000.</Value>
                <MinValue>150.</MinValue>
                <ValueType>Length</ValueType>
            </Parameter>

            <Parameter>
                <Name>Separator</Name>
                <ValueType>Separator</ValueType>
            </Parameter>

            <Parameter>
                <Name>FormRadioGroup</Name>
                <Text>Form</Text>
                <TextId>4005</TextId>
                <Value>A</Value>
                <ValueType>RadioButtonGroup</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>FormRadioButtonA</Name>
                        <Text>A</Text>
                        <TextId>4006</TextId>
                        <Value>A</Value>
                        <ValueType>RadioButton</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>FormRadioButtonB</Name>
                        <Text>B</Text>
                        <TextId>4007</TextId>
                        <Value>B</Value>
                        <ValueType>RadioButton</ValueType>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>FormAPicture</Name>
                <Value>images\FormA.png</Value>
                <Orientation>Middle</Orientation>
                <ValueType>Picture</ValueType>
                <Visible>FormRadioGroup == 'A'</Visible>
            </Parameter>

            <Parameter>
                <Name>FormBPicture</Name>
                <Value>images\FormB.png</Value>
                <Orientation>Middle</Orientation>
                <ValueType>Picture</ValueType>
                <Visible>FormRadioGroup == 'B'</Visible>
            </Parameter>

            <Parameter>
                <Name>Separator</Name>
                <ValueType>Separator</ValueType>
                <Visible>FormRadioGroup == 'B'</Visible>
            </Parameter>

            <Parameter>
                <Name>ZoneCountRow</Name>
                <Text>Zone count</Text>
                <TextId>4008</TextId>
                <ValueType>Row</ValueType>
                <Visible>FormRadioGroup == 'B'</Visible>
                <Parameters>
                    <Parameter>
                        <Name>MINUS_COUNT_BTN</Name>
                        <Text />
                        <EventId>MINUS_COUNT</EventId>
                        <Value>8520</Value>
                        <WidthInRow>10</WidthInRow>
                        <ValueType>PictureResourceButton</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>ZoneCount</Name>
                        <Text>Number of zones</Text>
                        <TextId>4009</TextId>
                        <Value>1</Value>
                        <MinValue>1</MinValue>
                        <ValueType>Integer</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>PLUS_COUNT_BTN</Name>
                        <Text />
                        <EventId>PLUS_COUNT</EventId>
                        <Value>8519</Value>
                        <WidthInRow>10</WidthInRow>
                        <ValueType>PictureResourceButton</ValueType>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>ZoneGap</Name>
                <Text>Angular gap between zones</Text>
                <TextId>4010</TextId>
                <Value>0.5</Value>
                <MinValue>0.</MinValue>
                <MaxValue>180.</MaxValue>
                <ValueType>Angle</ValueType>
                <Visible>FormRadioGroup == 'B'</Visible>
            </Parameter>

            <Parameter>
                <Name>Separator</Name>
                <ValueType>Separator</ValueType>
            </Parameter>

            <Parameter>
                <Name>DistributionDirection</Name>
                <Text>Direction</Text>
                <TextId>4011</TextId>
                <Value>0</Value>
                <ValueList>0|1</ValueList>
                <ValueTextList>from inside to outside|from outside to inside</ValueTextList>
                <ValueTextIdList>4012|4013</ValueTextIdList>
                <ValueList2>12283|12285</ValueList2>
                <ValueType>PictureResourceButtonList</ValueType>
            </Parameter>

            <Parameter>
                <Name>CircularSpacingRow</Name>
                <Text>Bar spacing</Text>
                <TextId>4014</TextId>
                <ValueType>Row</ValueType>
                <Value>OVERALL:1</Value>
                <Parameters>
                    <Parameter>
                        <Name>InfoPicture</Name>
                        <Text>Define the spacing between bars, in millimeters.

• Constant spacing: 250
  Repeats a spacing of 250 mm up to the zone boundary.

• Repetitions: 150 ; 3*250 ; 500
  Applies one spacing of 150 mm, then three of 250 mm, then one of 500 mm (within the zone boundary).

Spacings follow the selected distribution direction and must be strictly positive.</Text>
                        <TextId>4015</TextId>
                        <Value>AllplanSettings.PictResPalette.eHotinfo</Value>
                        <ValueType>Picture</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>CircularBarSpacing</Name>
                        <Text> </Text>
                        <Value>250</Value>
                        <ValueType>String</ValueType>
                    </Parameter>
                </Parameters>
            </Parameter>

        </Parameters>

    </Page>

    <Page>

        <Name>HeightPlacementPage</Name>
        <Text>Height placement</Text>
        <TextId>5001</TextId>
        <Visible>CircularRebarCheckBox or RadialRebarCheckBox</Visible>
        <Parameters>

            <Parameter>
                <Name>DistributionCheckBox</Name>
                <Text>Enable height placement</Text>
                <TextId>5002</TextId>
                <Value>False</Value>
                <ValueType>CheckBox</ValueType>
            </Parameter>

            <Parameter>
                <Name>DistribTypeRadioGroup</Name>
                <Text>By</Text>
                <TextId>5003</TextId>
                <Value>1</Value>
                <ValueType>RadioButtonGroup</ValueType>
                <Visible>DistributionCheckBox</Visible>
                <Parameters>
                    <Parameter>
                        <Name>DistribTypeValue0</Name>
                        <Text>Count</Text>
                        <TextId>5004</TextId>
                        <Value>0</Value>
                        <ValueType>RadioButton</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>DistribTypeValue1</Name>
                        <Text>Spacing</Text>
                        <TextId>5005</TextId>
                        <Value>1</Value>
                        <ValueType>RadioButton</ValueType>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>DistribCount</Name>
                <Text>Count</Text>
                <TextId>5006</TextId>
                <Value>5</Value>
                <MinValue>1</MinValue>
                <ValueType>Integer</ValueType>
                <Visible>DistributionCheckBox and DistribTypeRadioGroup == 0</Visible>
            </Parameter>

            <Parameter>
                <Name>DistribSpacing</Name>
                <Text>Spacing</Text>
                <TextId>5007</TextId>
                <Value>250.</Value>
                <MinValue>50</MinValue>
                <ValueType>Length</ValueType>
                <Visible>DistributionCheckBox and DistribTypeRadioGroup == 1</Visible>
            </Parameter>

            <Parameter>
                <Name>DistribHeight</Name>
                <Text>Distribution height</Text>
                <TextId>5008</TextId>
                <Value>1000.</Value>
                <MinValue>100.</MinValue>
                <ValueType>Length</ValueType>
                <Visible>DistributionCheckBox</Visible>
            </Parameter>

        </Parameters>

    </Page>

    <Page>

        <Name>OptionsPage</Name>
        <Text>Options</Text>
        <TextId>6001</TextId>
        <Parameters>

            <Parameter>
                <Name>TextExpander</Name>
                <Text>Text</Text>
                <TextId>6002</TextId>
                <ValueType>Expander</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>ShowTextCheckBox</Name>
                        <Text>Show text?</Text>
                        <TextId>6003</TextId>
                        <Value>True</Value>
                        <ValueType>CheckBox</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                        <Visible>ShowTextCheckBox</Visible>
                    </Parameter>
                    <Parameter>
                        <Name>FontId</Name>
                        <Text>Font ID</Text>
                        <TextId>6004</TextId>
                        <Value>21</Value>
                        <ValueType>Font</ValueType>
                        <Visible>ShowTextCheckBox</Visible>
                    </Parameter>
                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                        <Visible>ShowTextCheckBox</Visible>
                    </Parameter>
                    <Parameter>
                        <Name>FontHeight</Name>
                        <Text>Font height</Text>
                        <TextId>6005</TextId>
                        <Value>10.</Value>
                        <MinValue>1.</MinValue>
                        <MaxValue>100.</MaxValue>
                        <ValueType>Double</ValueType>
                        <Visible>ShowTextCheckBox</Visible>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>FormatExpander</Name>
                <Text>Format</Text>
                <TextId>6006</TextId>
                <ValueType>Expander</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>CommonProp</Name>
                        <Text>PythonPart</Text>
                        <TextId>6007</TextId>
                        <Value>CommonProperties(HelpConstruction(1))</Value>
                        <ValueType>CommonProperties</ValueType>
                        <Visible>|DrawOrder:False</Visible>
                    </Parameter>
                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                    </Parameter>
                    <Parameter>
                        <Name>ReinfProp</Name>
                        <Text>Reinforcement</Text>
                        <TextId>6008</TextId>
                        <Value>CommonProperties(Layer(3864))</Value>
                        <ValueType>CommonProperties</ValueType>
                        <Visible>|Color:False|Pen:False|Stroke:False|HelpConstruction:False|DrawOrder:False</Visible>
                    </Parameter>
                </Parameters>
            </Parameter>

        </Parameters>

    </Page>

    <Page>

        <Name>__HiddenPage__</Name>
        <Text />

        <Parameters>

            <Parameter>
                <Name>RadialHookRotation</Name>
                <Text />
                <Value>0.</Value>
                <ValueType>Double</ValueType>
            </Parameter>

        </Parameters>

    </Page>

</Element>