//Maya ASCII 2027ff03 scene
//Name: 19_elastoplastic_dent_crumple.ma
//Last modified: Sat, Dec 19, 2026 06:43:55 PM
//Codeset: 1252
requires maya "2027ff03";
requires -nodeType "UsdDefaultSettings" -dataType "pxrUsdStageData" "mayaUsdPlugin" "0.38.0";
requires -nodeType "bifrostGraphShape" -dataType "bifData" -dataType "bifClosure"
		 -dataType "bifFCurveData" "bifrostGraph" "3.3.0.16-202610170919-363a85a";
currentUnit -l centimeter -a degree -t film;
fileInfo "application" "maya";
fileInfo "product" "Maya 2027";
fileInfo "version" "2027";
fileInfo "cutIdentifier" "202611131425-e0ccee1081";
fileInfo "osv" "Windows 11 Pro v2009 (Build: 26300)";
fileInfo "UUID" "85D322A5-4AE1-4A87-906A-9886338F1456";
createNode transform -s -n "persp";
	rename -uid "AAF7DDBE-4BEC-842A-4FF7-A9BDDE529B62";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 48 130 ;
	setAttr ".r" -type "double3" -13.828650972280155 360 0 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "72E662D4-4711-E8D3-56D7-138EA683AF10";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "E698C626-4B82-9961-274F-EA8042C39874";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "F3D781BF-4371-E4E9-593F-F8980FEB7BD6";
	setAttr -k off ".v" no;
	setAttr ".rnd" no;
	setAttr ".coi" 1000.1;
	setAttr ".ow" 30;
	setAttr ".imn" -type "string" "top";
	setAttr ".den" -type "string" "top_depth";
	setAttr ".man" -type "string" "top_mask";
	setAttr ".hc" -type "string" "viewSet -t %camera";
	setAttr ".o" yes;
createNode transform -s -n "front";
	rename -uid "B8C34EC0-4340-6055-2F14-7DAC701A9EEB";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "397AA7E3-4839-24C9-A739-A4BFA9D62C1D";
	setAttr -k off ".v" no;
	setAttr ".rnd" no;
	setAttr ".coi" 1000.1;
	setAttr ".ow" 30;
	setAttr ".imn" -type "string" "front";
	setAttr ".den" -type "string" "front_depth";
	setAttr ".man" -type "string" "front_mask";
	setAttr ".hc" -type "string" "viewSet -f %camera";
	setAttr ".o" yes;
createNode transform -s -n "side";
	rename -uid "9E0CA504-4C1E-C0BF-0646-56821AF20A75";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "1D468B10-4897-74CA-510B-818C1AB5E692";
	setAttr -k off ".v" no;
	setAttr ".rnd" no;
	setAttr ".coi" 1000.1;
	setAttr ".ow" 30;
	setAttr ".imn" -type "string" "side";
	setAttr ".den" -type "string" "side_depth";
	setAttr ".man" -type "string" "side_mask";
	setAttr ".hc" -type "string" "viewSet -s %camera";
	setAttr ".o" yes;
createNode transform -n "inputs_grp";
	rename -uid "50EDAF0D-4B9A-5D13-1E28-C996462BE92D";
createNode transform -n "soda_can" -p "inputs_grp";
	rename -uid "0D7C8A7A-433B-49DB-294E-FF949F8243CB";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" -30 14.3 0 ;
	setAttr ".sp" -type "double3" -30 14.3 0 ;
createNode mesh -n "soda_canShape" -p "soda_can";
	rename -uid "FED893F0-4558-AEA1-E0D7-3A8D10EE52D1";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "paper_sheet" -p "inputs_grp";
	rename -uid "549AD297-4EBB-B06D-8E75-08AE0FBE0A96";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 30 25 0 ;
	setAttr ".sp" -type "double3" 30 25 0 ;
createNode mesh -n "paper_sheetShape" -p "paper_sheet";
	rename -uid "845071FC-4A63-BF38-B984-6EA5728A5489";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "colliders_grp";
	rename -uid "51012512-4917-FDB9-D6BB-5CBF42496420";
createNode transform -n "floor_collider" -p "colliders_grp";
	rename -uid "923517CC-4706-4B58-4D49-CD917F68730C";
	setAttr ".rp" -type "double3" 0 -2 0 ;
	setAttr ".sp" -type "double3" 0 -2 0 ;
createNode mesh -n "floor_colliderShape" -p "floor_collider";
	rename -uid "1AFFD071-43D2-393B-19AC-A080D0AB2341";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "can_press" -p "colliders_grp";
	rename -uid "F6B19175-406F-54A2-D2A1-B282D6F2D600";
createNode mesh -n "can_pressShape" -p "can_press";
	rename -uid "5A348E94-4605-1D0C-81CC-3CBC06DBC6C9";
	setAttr -k off ".v";
	setAttr ".ovs" no;
	setAttr ".ove" yes;
	setAttr ".ovc" 18;
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "paper_crusher_sphere" -p "colliders_grp";
	rename -uid "43DEE4CA-45AB-8B6D-0214-1687A8006C5E";
	setAttr -av ".v" yes;
	setAttr ".t" -type "double3" 30 25 0 ;
createNode mesh -n "paper_crusher_sphereShape" -p "paper_crusher_sphere";
	rename -uid "2F68C5D6-4D84-AA7F-8433-44BC4D269940";
	setAttr -k off ".v";
	setAttr ".ovs" no;
	setAttr ".ove" yes;
	setAttr ".ovc" 18;
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "sim_grp";
	rename -uid "BDB35238-4BB0-1C92-4B5D-3A859D3C5E65";
createNode transform -n "nedo_elastoplastic" -p "sim_grp";
	rename -uid "D9C603CB-45F6-2D69-907E-3E960B7AC7E5";
createNode bifrostGraphShape -n "nedo_elastoplasticShape" -p "nedo_elastoplastic";
	rename -uid "E9B872CA-4A0D-1427-D4B8-9298C3EA3456";
	addAttr -r false -ci true -k true -sn "can_geo" -ln "can_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "paper_geo" -ln "paper_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "floor_geo" -ln "floor_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "press_geo" -ln "press_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "crusher_sphere_geo" -ln "crusher_sphere_geo" 
		-dt "bifData" -dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	addAttr -w false -ci true -sn "Core__Graph__terminal__proxy" -ln "Core__Graph__terminal__proxy" 
		-ct "terminal_node_output_attribute" -dt "bifData";
	addAttr -w false -ci true -sn "out_geo_0" -ln "out_geo_0" -dt "bifData";
	addAttr -w false -ci true -sn "out_geo_1" -ln "out_geo_1" -dt "bifData";
	addAttr -w false -ci true -sn "Core__Graph__terminal__diagnostic" -ln "Core__Graph__terminal__diagnostic" 
		-ct "terminal_node_output_attribute" -dt "bifData";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"can_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"paper_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"floor_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"press_geo\"\n                                                },\n                            "
		+ "                    {\n                                                    \"metaName\": \"crusher_sphere_geo\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"0 1186\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n                            \"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaNam"
		+ "e\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_geo_0\"\n                                                },\n                                                {\n                                                    \"metaName\": \"out_geo_1\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n      "
		+ "                                      \"metaValue\": \"3690 1186\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Demo 19: Elastoplastic Soda Can Crush & Crumpled Paper\"\n                        },\n                      "
		+ "  {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"GPU Warp elastoplasticity (in-plane strain + hinge crease yielding) with zero CUDA Graph rebuilds.\\nLeft (Aluminum Can): Crushed by the descending press and stays permanently buckled when the press lifts (per-source damping = 6.0).\\nRight (Paper Sheet): Squeezed into a crumpled ball inside an inward-facing sphere collider (end_frame = 46), then drops cleanly onto the floor (per-source damping = 1.2).\\nTIP: Global solver damping is 0.0; each make_nedo_cloth node dials in its own local damping independently. Rewind to Frame 1 to restore both shapes.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n            "
		+ "                \"metaType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop2\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2. SOURCES & COLLIDERS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                           "
		+ " \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 420 2565\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop3\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop"
		+ "\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28da9652\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType"
		+ "\": \"string\",\n                            \"metaValue\": \"1010 60 420 540\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop4\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4. NEDO GPU SOLVER\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Wa"
		+ "rp CUDA Graph solver.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2835b073\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1610 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n "
		+ "                           \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28b0589c\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaVa"
		+ "lue\": \"2210 60 1300 1635\"\n                        }\n                    ]\n                }\n            ],\n            \"ports\": [\n                {\n                    \"portName\": \"can_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"paper_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"floor_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"press_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {"
		+ "\n                    \"portName\": \"crusher_sphere_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_geo_0\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_geo_1\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],\n            \"compoundNodes\": [\n                {\n                    \"nodeName\": \"make_nedo_cloth\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_cloth\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"g0\"\n                        ]\n   "
		+ "                 },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.g0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_cloth1\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_cloth\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"g0\"\n                     "
		+ "   ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.g0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 695\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_collider\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"g0\"\n       "
		+ "                 ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 1190\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_collider1\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"g0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460"
		+ " 1595\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_collider2\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"g0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 2000\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\",\n                    \"metadata"
		+ "\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1060 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n                    \"nodeType\": \"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\",\n                            \"s1\"\n                        ],\n                        \"colliders\": [\n                            \"c0\",\n                            \"c1\",\n                            \"c2\"\n                        ],\n                        \"influences\": [],\n                        \"constraints\": []\n                    },\n   "
		+ "                 \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet;Simulation::NeDO::make_nedo_strand\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:sources.s1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet;Simulation::NeDO::make_nedo_strand\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.c0:quick_create\",\n                            \"metaType\": \"string\",\n         "
		+ "                   \"metaValue\": \"Simulation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.c1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.c2:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n     "
		+ "                       \"metaValue\": \"1660 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2260 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array1\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n            "
		+ "                \"metaValue\": \"2260 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2700 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\":"
		+ " \"string\",\n                            \"metaValue\": \"2700 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3140 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals1\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                        "
		+ "    \"metaType\": \"string\",\n                            \"metaValue\": \"2700 950\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat1\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2700 1205\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material1\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\""
		+ ",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3140 535\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"terminal\",\n                    \"nodeType\": \"Core::Graph::terminal\",\n                    \"fanInPortNames\": {\n                        \"final\": [],\n                        \"proxy\": [\n                            \"p0\",\n                            \"p1\"\n                        ],\n                        \"diagnostic\": [\n                            \"d0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 2405\""
		+ "\n                        }\n                    ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".can_geo\",\n                    \"target\": \"make_nedo_cloth.geometry.g0\"\n                },\n                {\n                    \"source\": \".paper_geo\",\n                    \"target\": \"make_nedo_cloth1.geometry.g0\"\n                },\n                {\n                    \"source\": \".floor_geo\",\n                    \"target\": \"make_nedo_collider.geometry.g0\"\n                },\n                {\n                    \"source\": \".press_geo\",\n                    \"target\": \"make_nedo_collider1.geometry.g0\"\n                },\n                {\n                    \"source\": \".crusher_sphere_geo\",\n                    \"target\": \"make_nedo_collider2.geometry.g0\"\n                }"
		+ ",\n                {\n                    \"source\": \"make_nedo_cloth.cloth_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"make_nedo_cloth1.cloth_source\",\n                    \"target\": \"simulate_nedo.sources.s1\"\n                },\n                {\n                    \"source\": \"make_nedo_collider.collider\",\n                    \"target\": \"simulate_nedo.colliders.c0\"\n                },\n                {\n                    \"source\": \"make_nedo_collider1.collider\",\n                    \"target\": \"simulate_nedo.colliders.c1\"\n                },\n                {\n                    \"source\": \"make_nedo_collider2.collider\",\n                    \"target\": \"simulate_nedo.colliders.c2\"\n                },\n                {\n                    \"source\": "
		+ "\"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get_from_array.array\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get_from_array1.array\"\n                },\n                {\n                    \"source\": \"get_from_array.value\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\",\n                    \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat.standard_surface\",\n                    \"target\": "
		+ "\"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"get_from_array1.value\",\n                    \"target\": \"update_mesh_normals1.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals1.out_mesh\",\n                    \"target\": \"assign_material1.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat1.standard_surface\",\n                    \"target\": \"assign_material1.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n                    \"target\": \"terminal.proxy.p0\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n                    \"target\": \".out_geo_0\"\n                },\n        "
		+ "        {\n                    \"source\": \"assign_material1.out_geometry\",\n                    \"target\": \"terminal.proxy.p1\"\n                },\n                {\n                    \"source\": \"assign_material1.out_geometry\",\n                    \"target\": \".out_geo_1\"\n                },\n                {\n                    \"source\": \"simulate_nedo.diagnostic_geo\",\n                    \"target\": \"terminal.diagnostic.d0\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"make_nedo_cloth.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.25f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.stretch_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"120f\"\n   "
		+ "             },\n                {\n                    \"valueName\": \"make_nedo_cloth.area_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"150f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.bend_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.119999997f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.699999988f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"6f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.enable_plastic"
		+ "ity\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"true\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.yield_threshold\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.100000001f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.plastic_rate\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.550000012f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.max_plastic_strain\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.850000024f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth1.mass_density\",\n                    \"valueType\": \"float\",\n                    \"va"
		+ "lue\": \"0.180000007f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth1.stretch_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"140f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth1.area_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"180f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth1.bend_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0250000004f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth1.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.850000024f\"\n                },\n                {\n                    \""
		+ "valueName\": \"make_nedo_cloth1.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1.20000005f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth1.enable_plasticity\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"true\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth1.yield_threshold\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0149999997f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth1.plastic_rate\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.850000024f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth1.max_plastic_strain\",\n                    \"value"
		+ "Type\": \"float\",\n                    \"value\": \"0.899999976f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_collider.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.850000024f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_collider1.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0199999996f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_collider2.use_end_frame\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"true\"\n                },\n                {\n                    \"valueName\": \"make_nedo_collider2.end_frame\",\n                    \"valueType\": \"float\",\n                    \"value\": \"46f\"\n                },\n   "
		+ "             {\n                    \"valueName\": \"make_nedo_collider2.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0199999996f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.collision_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"100f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.self_collision_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"50f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.col"
		+ "lider_sign_mode\",\n                    \"valueType\": \"string\",\n                    \"value\": \"normal\"\n                },\n                {\n                    \"valueName\": \"get_from_array1.index\",\n                    \"valueType\": \"long\",\n                    \"value\": \"1\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.819999993f\",\n                        \"y\": \"0.850000024f\",\n                        \"z\": \"0.899999976f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.899999976f\"\n                },\n    "
		+ "            {\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.219999999f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.939999998f\",\n                        \"y\": \"0.920000017f\",\n                        \"z\": \"0.879999995f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.specular_roughness\",\n                "
		+ "    \"valueType\": \"float\",\n                    \"value\": \"0.779999971f\"\n                }\n            ],\n            \"reservedNodeNames\": [\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    \"name\": \"output\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.3.0.16\",\n                \"NeDO\": \"1.3.0\",\n                \"bif\": \"3.3.0.16\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.3.0.16-202610170919-363a85a";
	setAttr -k on ".can_geo";
	setAttr -k on ".paper_geo";
	setAttr -k on ".floor_geo";
	setAttr -k on ".press_geo";
	setAttr -k on ".crusher_sphere_geo";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "3C522BD8-4072-566A-9841-7EA306AD7E74";
	setAttr -s 2 ".lnk";
	setAttr -s 2 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderDescription";
	rename -uid "3183DB57-480E-69B9-ED2A-54B4DE495C7D";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".ard" -type "string" "UsdDefaultRenderDescription,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "11EB62E3-462E-EFA1-4589-D5A5345F8596";
createNode displayLayer -n "defaultLayer";
	rename -uid "099B4542-4D2A-C3A5-00B0-D6A162BFEDEB";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "558885D5-49C1-9244-0AA3-F5B3AF7CD2CA";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "8A69210D-4402-A9B1-D3BD-7EB1AE62AE2E";
	setAttr ".g" yes;
createNode polyCylinder -n "polyCylinder1";
	rename -uid "1FDAA20A-4CD7-F4C2-53E8-55B8F50FEB7F";
	setAttr ".r" 10;
	setAttr ".h" 28;
	setAttr ".sa" 24;
	setAttr ".sh" 14;
	setAttr ".sc" 2;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "FAC68510-40FF-F0B2-76B6-B9A9FBA94BC3";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 -30 14.300000000000001 0 1;
createNode polyPlane -n "polyPlane1";
	rename -uid "3CED6D9C-4BF6-957A-C311-039799EACE37";
	setAttr ".w" 32;
	setAttr ".h" 32;
	setAttr ".sw" 20;
	setAttr ".sh" 20;
createNode transformGeometry -n "transformGeometry2";
	rename -uid "FA1C9297-44A7-2D78-1020-0B9DDD6224DF";
	setAttr ".txf" -type "matrix" 0.96862833552286631 0.13613183479077176 -0.20791169081775937 0
		 -0.068738498280677837 0.95074252725379316 0.30226423163382676 0 0.23881827081762144 -0.27849016217376232 0.93027364957635594 0
		 30 25 0 1;
createNode polyCube -n "polyCube1";
	rename -uid "D728BF8B-4CA8-B2DE-C9F5-D18EB1D6CC32";
	setAttr ".w" 180;
	setAttr ".h" 4;
	setAttr ".d" 140;
createNode transformGeometry -n "transformGeometry3";
	rename -uid "32416935-454B-8EC6-B812-7AA2CD8276EF";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 0 -2 0 1;
createNode polyCube -n "polyCube2";
	rename -uid "1305B3D6-4708-7902-EAEF-03BF4CA51C39";
	setAttr ".w" 36;
	setAttr ".h" 12;
	setAttr ".d" 36;
createNode animCurveTL -n "can_press_translateX";
	rename -uid "E24B6606-4F0D-7111-47FC-2AA3DE6D3D0A";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr ".ktv[0]"  1 -30;
createNode animCurveTL -n "can_press_translateZ";
	rename -uid "E74FEB49-4778-C062-7F1F-B4AA4D2FC66B";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr ".ktv[0]"  1 0;
createNode animCurveTL -n "can_press_translateY";
	rename -uid "4E81F6CE-44CF-FBE3-D94E-01A354675A49";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 4 ".ktv[0:3]"  1 34.5 40 16.5 46 16.5 66 46;
createNode polySphere -n "polySphere1";
	rename -uid "E4762D50-4808-DB7B-F8E1-C18682BB92EE";
	setAttr ".r" 26;
	setAttr ".sh" 14;
createNode polyNormal -n "polyNormal1";
	rename -uid "AF947078-45B3-DD49-97AC-43A3E36613D4";
	setAttr ".ics" -type "componentList" 1 "f[*]";
	setAttr ".unm" no;
createNode animCurveTU -n "paper_crusher_sphere_scaleX";
	rename -uid "DB507AF1-4D47-E691-034A-279D2D69E011";
	setAttr ".tan" 2;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 1 40 0.32 46 0.32;
createNode animCurveTU -n "paper_crusher_sphere_scaleY";
	rename -uid "6092E145-44B5-1682-1C24-C09A515F543F";
	setAttr ".tan" 2;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 1 40 0.32 46 0.32;
createNode animCurveTU -n "paper_crusher_sphere_scaleZ";
	rename -uid "D43996E6-4CF9-37B4-9ED0-BB820A8A496C";
	setAttr ".tan" 2;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 1 40 0.32 46 0.32;
createNode animCurveTU -n "paper_crusher_sphere_visibility";
	rename -uid "62AE4581-40DB-C228-0448-E99D7B4B1F97";
	setAttr ".tan" 9;
	setAttr ".wgt" no;
	setAttr -s 2 ".ktv[0:1]"  1 1 47 0;
	setAttr -s 2 ".kot[0:1]"  5 5;
	setAttr -s 2 ".kox[0:1]"  0 0;
	setAttr -s 2 ".koy[0:1]"  0 0;
createNode animCurveTU -n "paper_crusher_sphereShape_visibility";
	rename -uid "DAEA8C61-4FBF-AEAA-3CCD-FDB92C71B233";
	setAttr ".tan" 9;
	setAttr ".wgt" no;
	setAttr -s 2 ".ktv[0:1]"  1 1 47 0;
	setAttr -s 2 ".kot[0:1]"  5 5;
	setAttr -s 2 ".kox[0:1]"  0 0;
	setAttr -s 2 ".koy[0:1]"  0 0;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "6A192B94-42CB-328C-3EA5-2CA9D3BA6B46";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "7E2ACD0E-4225-CE61-BF79-B3A815AAE5A3";
	setAttr ".b" -type "string" "playbackOptions -min 1 -max 120 -ast 1 -aet 120 ";
	setAttr ".st" 6;
select -ne :time1;
	setAttr ".o" 1;
	setAttr ".unw" 1;
select -ne :hardwareRenderingGlobals;
	setAttr ".otfna" -type "stringArray" 22 "NURBS Curves" "NURBS Surfaces" "Polygons" "Subdiv Surface" "Particles" "Particle Instance" "Fluids" "Strokes" "Image Planes" "UI" "Lights" "Cameras" "Locators" "Joints" "IK Handles" "Deformers" "Motion Trails" "Components" "Hair Systems" "Follicles" "Misc. UI" "Ornaments"  ;
	setAttr ".otfva" -type "Int32Array" 22 0 1 1 1 1 1
		 1 1 1 0 0 0 0 0 0 0 0 0
		 0 0 0 0 ;
	setAttr ".fprt" yes;
	setAttr ".rtfm" 1;
select -ne :renderPartition;
	setAttr -s 2 ".st";
select -ne :renderGlobalsList1;
select -ne :defaultShaderList1;
	setAttr -s 6 ".s";
select -ne :postProcessList1;
	setAttr -s 2 ".p";
select -ne :defaultRenderingList1;
select -ne :standardSurface1;
	setAttr ".bc" -type "float3" 0.40000001 0.40000001 0.40000001 ;
	setAttr ".sr" 0.5;
select -ne :openPBR_shader1;
	setAttr ".bc" -type "float3" 0.40000001 0.40000001 0.40000001 ;
	setAttr ".sr" 0.5;
select -ne :initialShadingGroup;
	setAttr -s 6 ".dsm";
	setAttr ".ro" yes;
select -ne :initialParticleSE;
	setAttr ".ro" yes;
select -ne :defaultRenderGlobals;
	addAttr -ci true -h true -sn "dss" -ln "defaultSurfaceShader" -dt "string";
	setAttr ".dss" -type "string" "openPBR_shader1";
select -ne :defaultResolution;
	setAttr ".pa" 1;
select -ne :defaultColorMgtGlobals;
	setAttr ".cfe" yes;
	setAttr ".cfp" -type "string" "<MAYA_RESOURCES>/OCIO-configs/Maya2022-default/config.ocio";
	setAttr ".vtn" -type "string" "ACES 1.0 SDR-video (sRGB)";
	setAttr ".vn" -type "string" "ACES 1.0 SDR-video";
	setAttr ".dn" -type "string" "sRGB";
	setAttr ".wsn" -type "string" "ACEScg";
	setAttr ".otn" -type "string" "ACES 1.0 SDR-video (sRGB)";
	setAttr ".potn" -type "string" "ACES 1.0 SDR-video (sRGB)";
select -ne :hardwareRenderGlobals;
	setAttr ".ctrs" 256;
	setAttr ".btrs" 512;
connectAttr "transformGeometry1.og" "soda_canShape.i";
connectAttr "transformGeometry2.og" "paper_sheetShape.i";
connectAttr "transformGeometry3.og" "floor_colliderShape.i";
connectAttr "can_press_translateX.o" "can_press.tx";
connectAttr "can_press_translateZ.o" "can_press.tz";
connectAttr "can_press_translateY.o" "can_press.ty";
connectAttr "polyCube2.out" "can_pressShape.i";
connectAttr "paper_crusher_sphere_scaleX.o" "paper_crusher_sphere.sx";
connectAttr "paper_crusher_sphere_scaleY.o" "paper_crusher_sphere.sy";
connectAttr "paper_crusher_sphere_scaleZ.o" "paper_crusher_sphere.sz";
connectAttr "paper_crusher_sphere_visibility.o" "paper_crusher_sphere.v";
connectAttr "paper_crusher_sphereShape_visibility.o" "paper_crusher_sphereShape.v"
		;
connectAttr "polyNormal1.out" "paper_crusher_sphereShape.i";
connectAttr "soda_canShape.w" "nedo_elastoplasticShape.can_geo";
connectAttr "paper_sheetShape.w" "nedo_elastoplasticShape.paper_geo";
connectAttr "floor_colliderShape.w" "nedo_elastoplasticShape.floor_geo";
connectAttr "can_pressShape.w" "nedo_elastoplasticShape.press_geo";
connectAttr "paper_crusher_sphereShape.w" "nedo_elastoplasticShape.crusher_sphere_geo"
		;
connectAttr ":time1.o" "nedo_elastoplasticShape.Simulation__time";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "polyCylinder1.out" "transformGeometry1.ig";
connectAttr "polyPlane1.out" "transformGeometry2.ig";
connectAttr "polyCube1.out" "transformGeometry3.ig";
connectAttr "polySphere1.out" "polyNormal1.ip";
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "soda_canShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "paper_sheetShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "floor_colliderShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "can_pressShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "paper_crusher_sphereShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_elastoplasticShape.iog" ":initialShadingGroup.dsm" -na;
// End of 19_elastoplastic_dent_crumple.ma
