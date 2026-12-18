<?xml version="1.0" encoding="UTF-8"?>

<Element
    xmlns:xsi='http://www.w3.org/2001/XMLSchema-instance'
    xsi:noNamespaceSchemaLocation='https://pythonparts.allplan.com/2027/schemas/PythonPart.xsd'>

    <LanguageFile>OpeningElevationLabel</LanguageFile>

    <Script>
        <Name>allplan_france\Engineering\OpeningElevationLabel\__init__.py</Name>
        <Title>Opening elevation label</Title>
        <TextId>1001</TextId>
        <MoveEvent>True</MoveEvent>
        <Version>1.0</Version>
        <Uuid>a7c3e915-4d2b-4f6e-8b1a-3e9d05c7f218</Uuid>
    </Script>

    <Constants>
        <Constant>
            <Name>README</Name>
            <Value>9999</Value>
            <ValueType>Integer</ValueType>
        </Constant>
    </Constants>

    <Page>

        <Name>AnnotationPage</Name>
        <Text>Annotation</Text>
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
                        <Value>https://github.com/AllplanFr/PythonPartsFr/blob/main/PythonPartsScripts/allplan_france/Engineering/OpeningElevationLabel/README.md</Value>
                    </Parameter>
                </Parameters>
            </Parameter>

            <Parameter>
                <Name>DisplayExpander</Name>
                <Text>Display</Text>
                <TextId>3001</TextId>
                <ValueType>Expander</ValueType>
                <Parameters>

                    <Parameter>
                        <Name>ElevationMode</Name>
                        <Text>Elevation type</Text>
                        <TextId>3002</TextId>
                        <Value>Relative</Value>
                        <ValueType>StringComboBox</ValueType>
                        <ValueList>Relative|Absolute</ValueList>
                        <ValueList_TextIds>3003|3004</ValueList_TextIds>
                    </Parameter>

                    <Parameter>
                        <Name>GeorefPointOffset</Name>
                        <Text>Georeferencing</Text>
                        <TextId>3005</TextId>
                        <Value>False</Value>
                        <ValueType>CheckBox</ValueType>
                    </Parameter>

                    <Parameter>
                        <Name>GeorefZOffset</Name>
                        <Text>Altimetry</Text>
                        <TextId>3006</TextId>
                        <Value>0</Value>
                        <ValueType>Length</ValueType>
                        <Enable>False</Enable>
                        <Visible>GeorefPointOffset</Visible>
                    </Parameter>

                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                    </Parameter>

                    <Parameter>
                        <Name>AnnotateDoors</Name>
                        <Text>Doors</Text>
                        <TextId>3007</TextId>
                        <Value>True</Value>
                        <ValueType>CheckBox</ValueType>
                        <Visible>__is_input_mode()</Visible>
                    </Parameter>

                    <Parameter>
                        <Name>PrefixDoor</Name>
                        <Text>Door prefix</Text>
                        <TextId>3008</TextId>
                        <Value>Seuil</Value>
                        <ValueType>String</ValueType>
                        <Visible>AnnotateDoors</Visible>
                    </Parameter>

                    <Parameter>
                        <Name>AnnotateWindows</Name>
                        <Text>Windows</Text>
                        <TextId>3009</TextId>
                        <Value>True</Value>
                        <ValueType>CheckBox</ValueType>
                        <Visible>__is_input_mode()</Visible>
                    </Parameter>

                    <Parameter>
                        <Name>PrefixWindow</Name>
                        <Text>Window prefix</Text>
                        <TextId>3010</TextId>
                        <Value>All.</Value>
                        <ValueType>String</ValueType>
                        <Visible>AnnotateWindows</Visible>
                    </Parameter>

                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                    </Parameter>

                    <Parameter>
                        <Name>ValueUnit</Name>
                        <Text>Value unit</Text>
                        <TextId>3011</TextId>
                        <Value>m</Value>
                        <ValueType>StringComboBox</ValueType>
                        <ValueList>m|cm|mm</ValueList>
                        <ValueList_TextIds>3012|3013|3014</ValueList_TextIds>
                    </Parameter>

                    <Parameter>
                        <Name>ShowSign</Name>
                        <Text>Show sign</Text>
                        <TextId>3015</TextId>
                        <Value>True</Value>
                        <ValueType>CheckBox</ValueType>
                    </Parameter>

                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                    </Parameter>

                    <Parameter>
                        <Name>Side</Name>
                        <Text>Side of wall</Text>
                        <TextId>3016</TextId>
                        <Value>1</Value>
                        <ValueType>RadioButtonGroup</ValueType>
                        <Parameters>
                            <Parameter>
                                <Name>SideButtonValue0</Name>
                                <Text>Up</Text>
                                <TextId>3017</TextId>
                                <Value>0</Value>
                                <ValueType>RadioButton</ValueType>
                            </Parameter>
                            <Parameter>
                                <Name>SideButtonValue1</Name>
                                <Text>Down</Text>
                                <TextId>3018</TextId>
                                <Value>1</Value>
                                <ValueType>RadioButton</ValueType>
                            </Parameter>
                        </Parameters>
                    </Parameter>

                    <Parameter>
                        <Name>LabelOffset</Name>
                        <Text>Label offset</Text>
                        <TextId>3019</TextId>
                        <Value>100</Value>
                        <ValueType>Integer</ValueType>
                        <ValueSlider>True</ValueSlider>
                        <MinValue>-2000</MinValue>
                        <MaxValue>2000</MaxValue>
                        <IntervalValue>50</IntervalValue>
                    </Parameter>
                </Parameters>
            </Parameter>

        </Parameters>

    </Page>

    <Page>

        <Name>OptionsPage</Name>
        <Text>Options</Text>
        <TextId>2002</TextId>

        <Parameters>

            <Parameter>
                <Name>FormatExpander</Name>
                <Text>Format</Text>
                <TextId>3020</TextId>
                <ValueType>Expander</ValueType>
                <Parameters>

                    <Parameter>
                        <Name>TextFontId</Name>
                        <Text>Font</Text>
                        <TextId>3021</TextId>
                        <Value>21</Value>
                        <ValueType>Font</ValueType>
                    </Parameter>

                    <Parameter>
                        <Name>TextFontEmphasis</Name>
                        <Text>Emphasis</Text>
                        <TextId>3022</TextId>
                        <Value>0</Value>
                        <ValueType>FontEmphasis</ValueType>
                        <Constraint>TextFontId</Constraint>
                    </Parameter>

                    <Parameter>
                        <Name>TextHeight</Name>
                        <Text>Text height</Text>
                        <TextId>3023</TextId>
                        <Value>2.</Value>
                        <ValueType>Length</ValueType>
                        <MinValue>0.5</MinValue>
                        <MaxValue>50.</MaxValue>
                    </Parameter>

                    <Parameter>
                        <Name>DecimalCount</Name>
                        <Text>Decimal places</Text>
                        <TextId>3024</TextId>
                        <Value>2</Value>
                        <ValueList>0|1|2|3|4</ValueList>
                        <ValueType>IntegerComboBox</ValueType>
                    </Parameter>

                    <Parameter>
                        <Name>Separator</Name>
                        <ValueType>Separator</ValueType>
                    </Parameter>

                    <Parameter>
                        <Name>ComProps</Name>
                        <Text />
                        <Value>CommonProperties(Layer(3746))</Value>
                        <ValueType>CommonProperties</ValueType>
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
                <Name>SourceElementHash</Name>
                <Value />
                <ValueType>String</ValueType>
            </Parameter>

            <Parameter>
                <Name>OpeningIfcId</Name>
                <Value />
                <ValueType>String</ValueType>
            </Parameter>

            <Parameter>
                <Name>WallUUID</Name>
                <Value />
                <ValueType>String</ValueType>
            </Parameter>

            <Parameter>
                <Name>InputPoint</Name>
                <Value>Point3D(0,0,0)</Value>
                <ValueType>Point3D</ValueType>
            </Parameter>

            <Parameter>
                <Name>OffsetX</Name>
                <Value>0</Value>
                <ValueType>Length</ValueType>
            </Parameter>

            <Parameter>
                <Name>OffsetY</Name>
                <Value>0</Value>
                <ValueType>Length</ValueType>
            </Parameter>

            <Parameter>
                <Name>WallAngle</Name>
                <Value>0</Value>
                <ValueType>Double</ValueType>
            </Parameter>

            <Parameter>
                <Name>TimeStamp</Name>
                <Text />
                <Value>0</Value>
                <ValueType>Integer</ValueType>
            </Parameter>

            <Parameter>
                <Name>SkipMove</Name>
                <Value>False</Value>
                <ValueType>CheckBox</ValueType>
            </Parameter>

        </Parameters>

    </Page>

</Element>