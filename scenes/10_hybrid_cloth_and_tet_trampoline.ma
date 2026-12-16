//Maya ASCII 2027 scene
//Name: 10_hybrid_cloth_and_tet_trampoline.ma
//Last modified: Fri, Dec 11, 2026 07:43:38 PM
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
fileInfo "UUID" "5D84D0EC-40EB-D70D-9A10-5F87302FE8B2";
createNode transform -s -n "persp";
	rename -uid "A712940F-4A39-368E-0094-EE8C05C130F9";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 145 130 195 ;
	setAttr ".r" -type "double3" -15.633374442702547 36.634113875967401 -7.7288133191912383e-14 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "DAF20868-4684-0C8C-F98E-C89B16A38B8F";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "1E03C356-4F25-2982-C7D7-408024B3008C";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "D2443027-4962-3584-F786-019D6189832C";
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
	rename -uid "D3960682-4F2A-F8B4-580F-A98B07285293";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "5555A0B4-42DD-DD36-4079-9D9CA0259D10";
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
	rename -uid "75602491-4A61-61BB-D303-94A0477D4331";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "6EA9DB94-40BA-2273-F046-A89979EC8190";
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
	rename -uid "8B0E3FC7-4AF6-12FF-42DD-D49354707F8F";
createNode transform -n "cloth_net_in" -p "inputs_grp";
	rename -uid "1B69333A-4C48-0E6C-A3E0-2CA0AF9A17BF";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 0 65 0 ;
	setAttr ".sp" -type "double3" 0 65 0 ;
createNode mesh -n "cloth_net_inShape" -p "cloth_net_in";
	rename -uid "7DD9C003-4C4C-D7B4-324C-36929138AB99";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".gtag[0].gtagnm" -type "string" "pin_frame";
	setAttr ".gtag[0].gtagcmp" -type "componentList" 24 "vtx[0:25]" "vtx[49:50]" "vtx[74:75]" "vtx[99:100]" "vtx[124:125]" "vtx[149:150]" "vtx[174:175]" "vtx[199:200]" "vtx[224:225]" "vtx[249:250]" "vtx[274:275]" "vtx[299:300]" "vtx[324:325]" "vtx[349:350]" "vtx[374:375]" "vtx[399:400]" "vtx[424:425]" "vtx[449:450]" "vtx[474:475]" "vtx[499:500]" "vtx[524:525]" "vtx[549:550]" "vtx[574:575]" "vtx[599:624]";
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "jelly_ball_in" -p "inputs_grp";
	rename -uid "B1449CEE-49D7-51CF-D5BB-E989F39473C0";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" -18 115 0 ;
	setAttr ".sp" -type "double3" -18 115 0 ;
createNode mesh -n "jelly_ball_inShape" -p "jelly_ball_in";
	rename -uid "E70B22A1-4C07-5A17-09E5-6FB643A7F245";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "firm_ball_in" -p "inputs_grp";
	rename -uid "AC175ACB-44C9-2398-B1B8-74BC42129948";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 18 125 0 ;
	setAttr ".sp" -type "double3" 18 125 0 ;
createNode mesh -n "firm_ball_inShape" -p "firm_ball_in";
	rename -uid "F7CF7A65-4327-D8A6-FB7F-EE925C8D5F97";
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
	rename -uid "230870E1-4F75-E964-94E3-47B88DE39A62";
createNode transform -n "ground_plane" -p "colliders_grp";
	rename -uid "72E09EAF-4218-97E8-67CC-DF8BC1418C89";
createNode mesh -n "ground_planeShape" -p "ground_plane";
	rename -uid "6528CE92-43E8-9EE9-96A3-1483901E4BE6";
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
	rename -uid "FD048A42-4471-250A-6A9A-5E98582828C5";
createNode transform -n "nedo_hybrid_trampoline_graph" -p "sim_grp";
	rename -uid "B01A8427-456C-9102-1EEA-F8A5AF3666D5";
createNode bifrostGraphShape -n "nedo_hybrid_trampoline_graphShape" -p "nedo_hybrid_trampoline_graph";
	rename -uid "D0AEDBD2-4E60-9286-CF57-EC8E90B2DA6F";
	addAttr -r false -ci true -k true -sn "net_geo" -ln "net_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "jelly_geo" -ln "jelly_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "firm_geo" -ln "firm_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "ground_geo" -ln "ground_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -w false -ci true -sn "out_net" -ln "out_net" -dt "bifData";
	addAttr -w false -ci true -sn "out_jelly_ball" -ln "out_jelly_ball" -dt "bifData";
	addAttr -w false -ci true -sn "out_firm_ball" -ln "out_firm_ball" -dt "bifData";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"net_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"jelly_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"firm_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"ground_geo\"\n                                                }\n                             "
		+ "               ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"0 1111\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n                            \"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n      "
		+ "                                      \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_net\"\n                                                },\n                                                {\n                                                    \"metaName\": \"out_jelly_ball\"\n                                                },\n                                                {\n                                                    \"metaName\": \"out_firm_ball\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n        "
		+ "                                    \"metaValue\": \"5170 1111\"\n                                        }\n                                    ]\n                                },\n                                {\n                                    \"metaName\": \"output1\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\"\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 1111\"\n                                        }\n                                    ]\n                                }\n                          "
		+ "  ]\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"10 - COUPLED CLOTH + TET HYBRID TRAMPOLINE & DEFERRED `start_frame`\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Unified cloth + volumetric tet solver ru"
		+ "nning at full CUDA Graph speed (~60-75 FPS):\\n- A tight elastic cloth trampoline catches a squishy Jelly ball (frame 1), then a Firmer Rubber ball activates at `start_frame = 35` and bounces alongside it!\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop1\",\n                    \"metadata\": [\n                        {\n                            \"metaNam"
		+ "e\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1. FRAME-1 PREP & CACHING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Both `tetrahedralize_mesh` calls and the border-pin Component Tag are cached on frame 1 via `compute_on_frame`.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2"
		+ "83898a8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 1300 1060\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop2\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2. SOURCES & COLLIDERS\"\n                        },\n                        {\n "
		+ "                           \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1890 60 420 2025\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop3\",\n                    \"metadata\": [\n                        {\n                           "
		+ " \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28da9652\"\n               "
		+ "         },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2490 60 420 875\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop4\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4. NEDO GPU SOLVER\"\n                        },\n                        {\n                            \"me"
		+ "taName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Warp CUDA Graph solver.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2835b073\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3090 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaT"
		+ "ype\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28b0589c\"\n                        },\n                        {\n             "
		+ "               \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3690 60 1300 2385\"\n                        }\n                    ]\n                }\n            ],\n            \"ports\": [\n                {\n                    \"portName\": \"net_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"jelly_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"firm_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"ground_geo\",\n "
		+ "                   \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_net\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_jelly_ball\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_firm_ball\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],\n            \"compoundNodes\": [\n                {\n                    \"nodeName\": \"make_nedo_cloth\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_cloth\",\n                  "
		+ "  \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n             "
		+ "       \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 695\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet1\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n       "
		+ "             \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 1190\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_pin_constraint\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_pin_cons"
		+ "traint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_collider\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"c0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 1685\"\n                        "
		+ "}\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 535\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n                    \"nodeType\": \"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\",\n                            \"s1\",\n                            \"s2\"\n                        ],\n                        "
		+ "\"colliders\": [\n                            \"k0\"\n                        ],\n                        \"influences\": [],\n                        \"constraints\": [\n                            \"c0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:sources.s1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n               "
		+ "         },\n                        {\n                            \"metaName\": \"portMetadata:sources.s2:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.k0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::N"
		+ "eDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3140 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeNam"
		+ "e\": \"get_from_array1\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array2\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 710\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": "
		+ "\"get_component_tag\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_int\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compu"
		+ "te_on_frame\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"tetrahedralize_mesh\",\n                    \"nodeType\": \"Simulation::NeDO::tetrahedralize_mesh\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 455\"\n                        }\n                    ]\n                },\n                {\n                    \"no"
		+ "deName\": \"compute_on_frame1\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"tetrahedralize_mesh1\",\n                    \"nodeType\": \"Simulation::NeDO::tetrahedralize_mesh\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 790\"\n                        }\n                    ]\n                },\n                {\n     "
		+ "               \"nodeName\": \"compute_on_frame2\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 710\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 200\"\n                        }\n                    ]\n                },\n       "
		+ "         {\n                    \"nodeName\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 200\"\n                        }\n                    ]\n   "
		+ "             },\n                {\n                    \"nodeName\": \"update_mesh_normals1\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 950\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat1\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 1205\"\n                        "
		+ "}\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material1\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 535\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals2\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 1700\"\n     "
		+ "                   }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat2\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 1955\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material2\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaV"
		+ "alue\": \"4620 870\"\n                        }\n                    ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".net_geo\",\n                    \"target\": \"get_component_tag.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag.tag_indices\",\n                    \"target\": \"to_int.from\"\n                },\n                {\n                    \"source\": \"to_int.int\",\n                    \"target\": \"compute_on_frame.value_to_pull\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"nedo_pin_constraint.vertex_indices\"\n                },\n                {\n                    \"source\": \".jelly_geo\",\n                    \"target\": \"tetrahedralize_mes"
		+ "h.mesh\"\n                },\n                {\n                    \"source\": \"tetrahedralize_mesh.out_mesh\",\n                    \"target\": \"compute_on_frame1.value_to_pull\"\n                },\n                {\n                    \"source\": \".firm_geo\",\n                    \"target\": \"tetrahedralize_mesh1.mesh\"\n                },\n                {\n                    \"source\": \"tetrahedralize_mesh1.out_mesh\",\n                    \"target\": \"compute_on_frame2.value_to_pull\"\n                },\n                {\n                    \"source\": \".net_geo\",\n                    \"target\": \"make_nedo_cloth.geometry.m0\"\n                },\n                {\n                    \"source\": \"compute_on_frame1.cached_value\",\n                    \"target\": \"make_nedo_tet.geometry.m0\"\n                },\n                {\n                    \"source"
		+ "\": \"compute_on_frame2.cached_value\",\n                    \"target\": \"make_nedo_tet1.geometry.m0\"\n                },\n                {\n                    \"source\": \".ground_geo\",\n                    \"target\": \"make_nedo_collider.geometry.c0\"\n                },\n                {\n                    \"source\": \"make_nedo_cloth.cloth_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"make_nedo_tet.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s1\"\n                },\n                {\n                    \"source\": \"make_nedo_tet1.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s2\"\n                },\n                {\n                    \"source\": \"make_nedo_collider.collider\",\n                    \"target\": \"si"
		+ "mulate_nedo.colliders.k0\"\n                },\n                {\n                    \"source\": \"nedo_pin_constraint.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c0\"\n                },\n                {\n                    \"source\": \"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get_from_array.array\"\n                },\n                {\n                    \"source\": \"simulate_nedo.tet_mesh\",\n                    \"target\": \"get_from_array1.array\"\n                },\n                {\n                    \"source\": \"simulate_nedo.tet_mesh\",\n                    \"target\": \"get_from_array2.array\"\n                },\n                {\n       "
		+ "             \"source\": \"get_from_array.value\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\",\n                    \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat.standard_surface\",\n                    \"target\": \"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n                    \"target\": \".out_net\"\n                },\n                {\n                    \"source\": \"get_from_array1.value\",\n                    \"target\": \"update_mesh_normals1.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals1.out_mesh\",\n            "
		+ "        \"target\": \"assign_material1.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat1.standard_surface\",\n                    \"target\": \"assign_material1.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material1.out_geometry\",\n                    \"target\": \".out_jelly_ball\"\n                },\n                {\n                    \"source\": \"get_from_array2.value\",\n                    \"target\": \"update_mesh_normals2.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals2.out_mesh\",\n                    \"target\": \"assign_material2.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat2.standard_surface\",\n                    \"target\": \"assign_material2.sur"
		+ "face_material\"\n                },\n                {\n                    \"source\": \"assign_material2.out_geometry\",\n                    \"target\": \".out_firm_ball\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"make_nedo_cloth.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.5f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.stretch_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"220f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.area_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"300f\"\n                },\n                {\n                    \"valueName\": \"make_ned"
		+ "o_cloth.bend_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.00800000038f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.400000006f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"120f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"2500f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.volume_preservation\",\n                    \"valueType\": \"float\",\n                    \"val"
		+ "ue\": \"0.349999994f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.400000006f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.start_frame\",\n                    \"valueType\": \"float\",\n                    \"value\": \"35f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"220f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"45000f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.v"
		+ "olume_preservation\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.419999987f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.400000006f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.iterations\",\n                    \"valueType\": \"int\",\n                    \"value\": \"12L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.25f\"\n                },\n                {\n                    \"valueName\": \"get_from_array2.index\",\n                    \"valueType\": \"long\",\n                    \"value\": \"1\"\n"
		+ "                },\n                {\n                    \"valueName\": \"get_component_tag.tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_pin_frame_tag\"\n                },\n                {\n                    \"valueName\": \"tetrahedralize_mesh.tet_size_ratio\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.119999997f\"\n                },\n                {\n                    \"valueName\": \"tetrahedralize_mesh1.tet_size_ratio\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.119999997f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"sta"
		+ "ndard_surface_mat.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.200000003f\",\n                        \"y\": \"0.720000029f\",\n                        \"z\": \"0.680000007f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.5f"
		+ "\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.949999988f\",\n                        \"y\": \"0.349999994f\",\n                        \"z\": \"0.550000012f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.metalness\",\n                    \""
		+ "valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.200000003f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n  "
		+ "              {\n                    \"valueName\": \"standard_surface_mat2.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.25f\",\n                        \"y\": \"0.519999981f\",\n                        \"z\": \"0.920000017f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.specular_roughness\",\n                    \"valueTyp"
		+ "e\": \"float\",\n                    \"value\": \"0.349999994f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.surface_only_output\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"true\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.surface_only_output\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"true\"\n                }\n            ],\n            \"reservedNodeNames\": [\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    \"name\": \"output\"\n                },\n"
		+ "                {\n                    \"name\": \"output1\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.2.0.8\",\n                \"NeDO\": \"1.0.0\",\n                \"bif\": \"3.2.0.8\",\n                \"simulation\": \"3.2.0.8\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.2.0.8-202606111256-3f35fd9";
	setAttr -k on ".net_geo";
	setAttr -k on ".jelly_geo";
	setAttr -k on ".firm_geo";
	setAttr -k on ".ground_geo";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "754BC6A7-400C-5328-B4BC-D4BC07790F74";
	setAttr -s 3 ".lnk";
	setAttr -s 3 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderSettings";
	rename -uid "15D5C709-45BA-B496-C793-5E8E3BBDC482";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".asp" -type "string" "UsdDefaultRenderSettings,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "6A415F15-4F2E-74D1-6950-A4B6C34954E0";
createNode displayLayer -n "defaultLayer";
	rename -uid "69F6D771-46EF-8BF3-50D4-CE8682D6C62B";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "69F04606-4994-7505-8356-8DB81E474D1C";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "A070D433-4793-0F81-F6C4-F7B2D5DA9091";
	setAttr ".g" yes;
createNode standardSurface -n "frame_mat";
	rename -uid "DA02C6CE-49B0-7D77-FFDE-14A10D585A3F";
	setAttr ".bc" -type "float3" 0.28 0.30000001 0.34 ;
	setAttr ".sr" 0.5;
createNode shadingEngine -n "frame_matSG";
	rename -uid "D541815E-4BD3-9F13-5FB0-E19A236E0650";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo1";
	rename -uid "2AE213AF-407B-A928-D6F0-EE8A1F2DFF4C";
createNode polyPlane -n "polyPlane1";
	rename -uid "28BA7945-456B-1EAE-F610-C1A75E193C51";
	setAttr ".w" 120;
	setAttr ".h" 120;
	setAttr ".sw" 24;
	setAttr ".sh" 24;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "6CF86314-4C59-5EFB-BA9E-32B5A6765F83";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 0 65 0 1;
createNode polySphere -n "polySphere1";
	rename -uid "BD55B934-4626-4573-29A1-FFBB11501BAE";
	setAttr ".r" 14;
	setAttr ".sa" 16;
	setAttr ".sh" 12;
createNode transformGeometry -n "transformGeometry2";
	rename -uid "15096231-4DBD-38C6-0CFA-65BB4E14B381";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 -18 115 0 1;
createNode polySphere -n "polySphere2";
	rename -uid "E093A342-451C-FC31-CEB7-67BA81F4D5C8";
	setAttr ".r" 14;
	setAttr ".sa" 16;
	setAttr ".sh" 12;
createNode transformGeometry -n "transformGeometry3";
	rename -uid "BA919B6C-4927-E8D1-2B36-B38111E4C96D";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 18 125 0 1;
createNode polyPlane -n "polyPlane2";
	rename -uid "F124E207-41DB-B0A4-256C-4B815D117755";
	setAttr ".w" 350;
	setAttr ".h" 350;
	setAttr ".sw" 4;
	setAttr ".sh" 4;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "39DC48A5-43F7-6C4A-0910-569B1B8157E4";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "7F380559-431B-8CBB-3AD1-ECADE7CE993F";
	setAttr ".b" -type "string" "playbackOptions -min 1 -max 130 -ast 1 -aet 130 ";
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
	setAttr -s 4 ".dsm";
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
connectAttr "transformGeometry1.og" "cloth_net_inShape.i";
connectAttr "transformGeometry2.og" "jelly_ball_inShape.i";
connectAttr "transformGeometry3.og" "firm_ball_inShape.i";
connectAttr "polyPlane2.out" "ground_planeShape.i";
connectAttr ":time1.o" "nedo_hybrid_trampoline_graphShape.Simulation__time";
connectAttr "cloth_net_inShape.w" "nedo_hybrid_trampoline_graphShape.net_geo";
connectAttr "jelly_ball_inShape.w" "nedo_hybrid_trampoline_graphShape.jelly_geo"
		;
connectAttr "firm_ball_inShape.w" "nedo_hybrid_trampoline_graphShape.firm_geo";
connectAttr "ground_planeShape.w" "nedo_hybrid_trampoline_graphShape.ground_geo"
		;
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "frame_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "frame_matSG.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "frame_mat.oc" "frame_matSG.ss";
connectAttr "ground_planeShape.iog" "frame_matSG.dsm" -na;
connectAttr "frame_matSG.msg" "materialInfo1.sg";
connectAttr "polyPlane1.out" "transformGeometry1.ig";
connectAttr "polySphere1.out" "transformGeometry2.ig";
connectAttr "polySphere2.out" "transformGeometry3.ig";
connectAttr "frame_matSG.pa" ":renderPartition.st" -na;
connectAttr "frame_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "cloth_net_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "jelly_ball_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "firm_ball_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_hybrid_trampoline_graphShape.iog" ":initialShadingGroup.dsm" -na
		;
// End of 10_hybrid_cloth_and_tet_trampoline.ma
