//Maya ASCII 2027 scene
//Name: 03_attach_twist_animated.ma
//Last modified: Fri, Dec 11, 2026 07:43:37 PM
//Codeset: 1252
requires maya "2027";
requires -nodeType "UsdDefaultSettings" -dataType "pxrUsdStageData" "mayaUsdPlugin" "0.37.0";
requires -nodeType "bifrostGraphShape" -dataType "bifData" -dataType "bifClosure"
		 -dataType "bifFCurveData" "bifrostGraph" "3.2.0.8-202606111256-3f35fd9";
currentUnit -l centimeter -a degree -t film;
fileInfo "application" "maya";
fileInfo "product" "Maya 2027";
fileInfo "version" "2027";
fileInfo "cutIdentifier" "202607171511-52c21617ee";
fileInfo "osv" "Windows 11 Pro v2009 (Build: 26300)";
fileInfo "UUID" "2A7D96CE-4062-89F5-2D76-14B58A2BAE0E";
createNode transform -s -n "persp";
	rename -uid "8579F4A2-4D73-3486-4748-9FAC2A25C4D0";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 105 220 ;
	setAttr ".r" -type "double3" -12.059180689461849 0 0 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "BCCD738A-4BD1-D4F0-1029-B8A677759CBA";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "2A0BB418-45D2-8557-C3D0-3783900E50AA";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "EB0064E6-41E2-6FA6-2E9F-2D981891769C";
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
	rename -uid "0DCEE4BA-42DF-88F6-3B62-46B54E7A8B30";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "C3CCEB54-457E-C5A5-F637-7286F629E505";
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
	rename -uid "05EF838B-4A9B-5EB1-0385-60B6835F5CC6";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "9873C328-4604-B874-8559-F599B37EA668";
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
	rename -uid "BA0753B1-4AE5-E4EA-6424-AEBD0857E3B4";
createNode transform -n "cloth_ribbon_in" -p "inputs_grp";
	rename -uid "2FB65CC4-47FF-1EAB-FA51-729C9F73AC69";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 0 60 0 ;
	setAttr ".sp" -type "double3" 0 60 0 ;
createNode mesh -n "cloth_ribbon_inShape" -p "cloth_ribbon_in";
	rename -uid "06BE0392-468E-58F5-B0B3-F1913CE99F87";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr -s 2 ".gtag";
	setAttr ".gtag[0].gtagnm" -type "string" "left_clamp";
	setAttr ".gtag[0].gtagcmp" -type "componentList" 15 "vtx[0:1]" "vtx[37:38]" "vtx[74:75]" "vtx[111:112]" "vtx[148:149]" "vtx[185:186]" "vtx[222:223]" "vtx[259:260]" "vtx[296:297]" "vtx[333:334]" "vtx[370:371]" "vtx[407:408]" "vtx[444:445]" "vtx[481:482]" "vtx[518:519]";
	setAttr ".gtag[1].gtagnm" -type "string" "right_clamp";
	setAttr ".gtag[1].gtagcmp" -type "componentList" 15 "vtx[35:36]" "vtx[72:73]" "vtx[109:110]" "vtx[146:147]" "vtx[183:184]" "vtx[220:221]" "vtx[257:258]" "vtx[294:295]" "vtx[331:332]" "vtx[368:369]" "vtx[405:406]" "vtx[442:443]" "vtx[479:480]" "vtx[516:517]" "vtx[553:554]";
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "colliders_grp";
	rename -uid "67F4ACEC-4109-EDAB-C09F-40B42C330D04";
createNode transform -n "left_clamp_geo" -p "colliders_grp";
	rename -uid "08194C31-4BEE-E145-5C3E-BCB6FCC91038";
	setAttr ".t" -type "double3" -70 60 0 ;
createNode mesh -n "left_clamp_geoShape" -p "left_clamp_geo";
	rename -uid "DEDC3FB4-4AF6-EBF8-FA45-57BD516F03EF";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "right_clamp_geo" -p "colliders_grp";
	rename -uid "AB2F4C8C-493A-FBB5-1CE5-AA9DA6F05359";
	setAttr ".t" -type "double3" 70 60 0 ;
createNode mesh -n "right_clamp_geoShape" -p "right_clamp_geo";
	rename -uid "69CF9DC9-47C2-EF8A-C4F2-0AB6FD79E2FD";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "sim_grp";
	rename -uid "E18FF7F8-4B40-7918-9CFD-A0B767D5F714";
createNode transform -n "nedo_attach_twist_graph" -p "sim_grp";
	rename -uid "4417537C-42AF-8236-D666-D0B3A04C8D86";
createNode bifrostGraphShape -n "nedo_attach_twist_graphShape" -p "nedo_attach_twist_graph";
	rename -uid "F5072B6C-4BF4-70E1-60FD-188665C74225";
	addAttr -r false -ci true -k true -sn "cloth_geo" -ln "cloth_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "left_geo" -ln "left_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "right_geo" -ln "right_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -w false -ci true -sn "out_cloth" -ln "out_cloth" -dt "bifData";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"cloth_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"left_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"right_geo\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n    "
		+ "                                        \"metaType\": \"string\",\n                                            \"metaValue\": \"0 676\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n                            \"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_cloth"
		+ "\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 676\"\n                                        }\n                                    ]\n                                },\n                                {\n                                    \"metaName\": \"output1\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\"\n                                        },\n                                        {\n                     "
		+ "                       \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 676\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                        "
		+ "    \"metaValue\": \"03 - ATTACH TO ANIMATED GEOMETRY & 360-DEGREE TWIST\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Two animated Maya clamp meshes grab both ends of a Cotton cloth strip via `nedo_attach_constraint` and twist it 360 degrees.\\n- On frame 1, attached vertices bind to their closest triangles on `target_geometry` and follow smoothly across substeps.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"me"
		+ "taType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop1\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1. FRAME-1 PREP & CACHING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": "
		+ "\"Static `left_clamp` and `right_clamp` Component Tags (`point_*_tag`) are cached on frame 1 via `compute_on_frame`.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#283898a8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 1300 645\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop2\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                  "
		+ "          \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2. SOURCES & COLLIDERS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                    "
		+ "        \"metaType\": \"string\",\n                            \"metaValue\": \"1890 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop3\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                        "
		+ "    \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28da9652\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2490 60 420 1350\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop4\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \""
		+ "backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4. NEDO GPU SOLVER\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Warp CUDA Graph solver.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2835b073\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                         "
		+ "   \"metaValue\": \"3090 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"standard_surface_mat + assign_material on bifr"
		+ "ostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28b0589c\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3690 60 1300 885\"\n                        }\n                    ]\n                }\n            ],\n            \"ports\": [\n                {\n                    \"portName\": \"cloth_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"left_geo\",\n                    \"portDirection\": \"in"
		+ "put\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"right_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_cloth\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],\n            \"compoundNodes\": [\n                {\n                    \"nodeName\": \"make_nedo_cloth\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_cloth\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                    "
		+ "        \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_attach_constraint\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_attach_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 200\""
		+ "\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_attach_constraint1\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_attach_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 605\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                        "
		+ "    \"metaValue\": \"2540 1010\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n                    \"nodeType\": \"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\"\n                        ],\n                        \"colliders\": [],\n                        \"influences\": [],\n                        \"constraints\": [\n                            \"c0\",\n                            \"c1\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": "
		+ "\"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                 "
		+ "       },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3140 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_component_tag\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"met"
		+ "adata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_int\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata"
		+ "\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_component_tag1\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_int1\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": "
		+ "[\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 425\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame1\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                  "
		+ "  \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_materia"
		+ "l\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 200\"\n                        }\n                    ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".cloth_geo\",\n                    \"target\": \"get_component_tag.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag.tag_indices\",\n                    \"target\": \"to_int.from\"\n                },\n                {\n                    \"source\": \"to_int.int\",\n                    \"target\": \"compute_on_frame.value_to_pull\"\n                },\n                {\n                    \"source\": \".cloth_geo\",\n           "
		+ "         \"target\": \"get_component_tag1.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag1.tag_indices\",\n                    \"target\": \"to_int1.from\"\n                },\n                {\n                    \"source\": \"to_int1.int\",\n                    \"target\": \"compute_on_frame1.value_to_pull\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"nedo_attach_constraint.vertex_indices\"\n                },\n                {\n                    \"source\": \".left_geo\",\n                    \"target\": \"nedo_attach_constraint.target_geometry\"\n                },\n                {\n                    \"source\": \"compute_on_frame1.cached_value\",\n                    \"target\": \"nedo_attach_constraint1.vertex_indices\"\n "
		+ "               },\n                {\n                    \"source\": \".right_geo\",\n                    \"target\": \"nedo_attach_constraint1.target_geometry\"\n                },\n                {\n                    \"source\": \".cloth_geo\",\n                    \"target\": \"make_nedo_cloth.geometry.m0\"\n                },\n                {\n                    \"source\": \"make_nedo_cloth.cloth_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"nedo_attach_constraint.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c0\"\n                },\n                {\n                    \"source\": \"nedo_attach_constraint1.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c1\"\n                },\n                {\n                    "
		+ "\"source\": \"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get_from_array.array\"\n                },\n                {\n                    \"source\": \"get_from_array.value\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\",\n                    \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat.standard_surface\",\n                    \"target\": \"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n      "
		+ "              \"target\": \".out_cloth\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"make_nedo_cloth.stretch_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"12f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.area_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"22f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"8000f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint1.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"8000f\"\n            "
		+ "    },\n                {\n                    \"valueName\": \"nedo_solver_settings.iterations\",\n                    \"valueType\": \"int\",\n                    \"value\": \"12L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"get_component_tag.tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_left_clamp_tag\"\n                },\n                {\n                    \"valueName\": \"get_component_tag1.tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_right_clamp_tag\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base\","
		+ "\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.180000007f\",\n                        \"y\": \"0.720000029f\",\n                        \"z\": \"0.649999976f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {"
		+ "\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                }\n            ],\n            \"reservedNodeNames\": [\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    \"name\": \"output\"\n                },\n                {\n                    \"name\": \"output1\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.2.0.8\",\n                \"NeDO\": \"1.0.0\",\n                \"bif\": \"3.2.0.8\",\n                \"simulation\": \"3."
		+ "2.0.8\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.2.0.8-202606111256-3f35fd9";
	setAttr -k on ".cloth_geo";
	setAttr -k on ".left_geo";
	setAttr -k on ".right_geo";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "DE1495AF-4B82-2627-CC5C-C9A39DF50F72";
	setAttr -s 3 ".lnk";
	setAttr -s 3 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderSettings";
	rename -uid "7523D548-45CE-E3BF-A978-5D8F464B82B7";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".asp" -type "string" "UsdDefaultRenderSettings,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "ABB67D7E-462B-E219-FAB5-8DA58D186E1B";
createNode displayLayer -n "defaultLayer";
	rename -uid "C7909DC0-4564-46A0-2548-D5A3A1FD566E";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "647D2E83-420C-E54A-6614-9A8DE7BA6EA7";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "02EB341D-42C1-5A3D-BBA5-E7A652691886";
	setAttr ".g" yes;
createNode standardSurface -n "clamp_mat";
	rename -uid "9DA8E89A-4499-FB84-D0B1-AFB3F8408AD9";
	setAttr ".bc" -type "float3" 0.22 0.23999999 0.28 ;
	setAttr ".sr" 0.34999999403953552;
createNode shadingEngine -n "clamp_matSG";
	rename -uid "54507C7F-4D16-75DE-A171-98AAE5A25389";
	setAttr ".ihi" 0;
	setAttr -s 2 ".dsm";
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo1";
	rename -uid "EFBEE336-4937-C6EC-DDEB-3F8119EDBA3A";
createNode polyPlane -n "polyPlane1";
	rename -uid "01A683FB-4795-1C61-FD3A-22B5EA7A654A";
	setAttr ".w" 140;
	setAttr ".h" 55;
	setAttr ".sw" 36;
	setAttr ".sh" 14;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "439628DD-4905-93DD-9CA7-50AD043A5DAF";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 0 60 0 1;
createNode polyCube -n "polyCube1";
	rename -uid "735759B8-41FF-02BC-036B-3EBB567CAA7F";
	setAttr ".w" 6;
	setAttr ".h" 8;
	setAttr ".d" 62;
createNode animCurveTA -n "left_clamp_geo_rotateX";
	rename -uid "07520707-422C-05D5-6666-7494813EAF1F";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 2 ".ktv[0:1]"  1 0 90 360;
createNode animCurveTL -n "left_clamp_geo_translateX";
	rename -uid "5365A1C2-4E22-5DF5-C330-5A8303141C1C";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 2 ".ktv[0:1]"  1 -70 90 -58;
createNode polyCube -n "polyCube2";
	rename -uid "7A97BB14-4EAC-A73A-1D06-46AE627A4FCC";
	setAttr ".w" 6;
	setAttr ".h" 8;
	setAttr ".d" 62;
createNode animCurveTA -n "right_clamp_geo_rotateX";
	rename -uid "E3055CC3-4213-60B4-AC69-0FA9DFD025F3";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 2 ".ktv[0:1]"  1 0 90 -360;
createNode animCurveTL -n "right_clamp_geo_translateX";
	rename -uid "B53E014A-47F0-8102-D467-879CBE74E9E8";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 2 ".ktv[0:1]"  1 70 90 58;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "DD6CD764-4D53-7E81-C6FC-7BAF03CB9CDA";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "86874770-4D87-9993-7937-EE9DAA81BA17";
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
	setAttr -s 3 ".st";
select -ne :renderGlobalsList1;
select -ne :defaultShaderList1;
	setAttr -s 7 ".s";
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
	setAttr -s 2 ".dsm";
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
connectAttr "transformGeometry1.og" "cloth_ribbon_inShape.i";
connectAttr "left_clamp_geo_rotateX.o" "left_clamp_geo.rx";
connectAttr "left_clamp_geo_translateX.o" "left_clamp_geo.tx";
connectAttr "polyCube1.out" "left_clamp_geoShape.i";
connectAttr "right_clamp_geo_rotateX.o" "right_clamp_geo.rx";
connectAttr "right_clamp_geo_translateX.o" "right_clamp_geo.tx";
connectAttr "polyCube2.out" "right_clamp_geoShape.i";
connectAttr ":time1.o" "nedo_attach_twist_graphShape.Simulation__time";
connectAttr "cloth_ribbon_inShape.w" "nedo_attach_twist_graphShape.cloth_geo";
connectAttr "left_clamp_geoShape.w" "nedo_attach_twist_graphShape.left_geo";
connectAttr "right_clamp_geoShape.w" "nedo_attach_twist_graphShape.right_geo";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "clamp_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "clamp_matSG.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "clamp_mat.oc" "clamp_matSG.ss";
connectAttr "left_clamp_geoShape.iog" "clamp_matSG.dsm" -na;
connectAttr "right_clamp_geoShape.iog" "clamp_matSG.dsm" -na;
connectAttr "clamp_matSG.msg" "materialInfo1.sg";
connectAttr "polyPlane1.out" "transformGeometry1.ig";
connectAttr "clamp_matSG.pa" ":renderPartition.st" -na;
connectAttr "clamp_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "cloth_ribbon_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_attach_twist_graphShape.iog" ":initialShadingGroup.dsm" -na;
// End of 03_attach_twist_animated.ma
