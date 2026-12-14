//Maya ASCII 2027 scene
//Name: 16_cloth_tear_pull_apart.ma
//Last modified: Mon, Dec 14, 2026 10:42:49 AM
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
fileInfo "UUID" "25A136F6-401D-2A55-57BB-EA8475861409";
createNode transform -s -n "persp";
	rename -uid "ECD0F148-427A-8945-1BCE-DFB7F37ACB21";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 105 310 ;
	setAttr ".r" -type "double3" -1.8476102659945155 0 0 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "7F8174B6-40D0-F01D-8B14-6FB1177175C6";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "BCDF990C-4032-2E08-AF94-6F8EAB68A054";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "94C769D2-4F00-0A93-C378-AB8805788518";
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
	rename -uid "16F2788A-434F-01DE-6DE3-289FE4071528";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "987E1D24-4BF8-9A43-30B0-20ABC20F8C0C";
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
	rename -uid "CF1307E9-409F-FCAF-000C-8EA9DD076358";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "7942779D-474A-77CD-7CF4-01B69ABAEE71";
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
	rename -uid "F6431D75-4730-7673-07D4-C393364DD3D5";
createNode transform -n "cloth_banner_in" -p "inputs_grp";
	rename -uid "9E37FBDC-41BF-7F9B-1D9C-6C82AFFC9C36";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 0 100 0 ;
	setAttr ".sp" -type "double3" 0 100 0 ;
createNode mesh -n "cloth_banner_inShape" -p "cloth_banner_in";
	rename -uid "043D1E62-4DA7-91F3-B93C-A2A408FCBFB6";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr -s 3 ".gtag";
	setAttr ".gtag[0].gtagnm" -type "string" "pin_top";
	setAttr ".gtag[0].gtagcmp" -type "componentList" 1 "vtx[928:956]";
	setAttr ".gtag[1].gtagnm" -type "string" "grab_left";
	setAttr ".gtag[1].gtagcmp" -type "componentList" 5 "vtx[0:8]" "vtx[29:37]" "vtx[58:66]" "vtx[87:95]" "vtx[116:124]";
	setAttr ".gtag[2].gtagnm" -type "string" "grab_right";
	setAttr ".gtag[2].gtagcmp" -type "componentList" 5 "vtx[20:28]" "vtx[49:57]" "vtx[78:86]" "vtx[107:115]" "vtx[136:144]";
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "colliders_grp";
	rename -uid "4A58716A-4E59-F404-49BE-3C9961454759";
createNode transform -n "left_pull_clamp" -p "colliders_grp";
	rename -uid "ED117833-4160-9063-F43E-ABBF4F6EE155";
	setAttr ".rp" -type "double3" -42 36 0 ;
	setAttr ".sp" -type "double3" -42 36 0 ;
createNode mesh -n "left_pull_clampShape" -p "left_pull_clamp";
	rename -uid "289030A0-4807-2A94-1C7F-C3A9B9D67D48";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "right_pull_clamp" -p "colliders_grp";
	rename -uid "9A97F55B-4C10-46D6-4F08-EE96D533A5A7";
	setAttr ".rp" -type "double3" 42 36 0 ;
	setAttr ".sp" -type "double3" 42 36 0 ;
createNode mesh -n "right_pull_clampShape" -p "right_pull_clamp";
	rename -uid "EB3917E1-4B6C-5442-DCBA-32B6D748E113";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "ground_plane" -p "colliders_grp";
	rename -uid "F74E75A5-436E-CA63-307F-59B9D913E367";
createNode mesh -n "ground_planeShape" -p "ground_plane";
	rename -uid "96AD796E-49B4-FDEA-F34E-EA9151E3BECF";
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
	rename -uid "C2589D14-4B86-A9EC-A6CA-60BD687DA6E0";
createNode transform -n "nedo_tear_pull_graph" -p "sim_grp";
	rename -uid "622150CA-4B6C-BDD7-2CE7-389E233455B0";
createNode bifrostGraphShape -n "nedo_tear_pull_graphShape" -p "nedo_tear_pull_graph";
	rename -uid "7EA624EE-4649-349D-1A9D-91A09358AA9F";
	addAttr -r false -ci true -k true -sn "cloth_geo" -ln "cloth_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "clamp_l_geo" -ln "clamp_l_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "clamp_r_geo" -ln "clamp_r_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "ground_geo" -ln "ground_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -w false -ci true -sn "out_cloth" -ln "out_cloth" -dt "bifData";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"cloth_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"clamp_l_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"clamp_r_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"ground_geo\"\n                                                }\n                      "
		+ "                      ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"0 817\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n                            \"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n"
		+ "                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_cloth\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 817\"\n                                        }\n                                    ]\n                                },\n                                {\n                                    \"metaName\": \"output1\",\n                                    \"metadata\": [\n                                  "
		+ "      {\n                                            \"metaName\": \"io_ports\"\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 817\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\""
		+ "\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"16 - REAL-TIME CLOTH TEARING: TOP PINNED & PULLED APART (CUDA GRAPH)\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Inspired by the original NeDO paper fracture demo: a hanging cloth banner is pinned along the top and ripped up the middle by two opposing bottom clamps!\\n- Switch `make_nedo_cloth.tear_mode` between `Triangle Erosion` (max FPS) and `Pre-Split Seams` (crisp zero-gap seam tear).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                 "
		+ "           \"metaType\": \"string\",\n                            \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop1\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": "
		+ "\"1. FRAME-1 PREP & CACHING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"`point_pin_top_tag`, `point_grab_left_tag`, and `point_grab_right_tag` are cached once on frame 1 via `compute_on_frame`.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#283898a8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 1300 900\"\n                        }\n                    ]\n                },\n               "
		+ " {\n                    \"metaName\": \"backdrop2\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2. SOURCES & COLLIDERS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n                        },\n                        {\n                            \"metaName\": \"color\","
		+ "\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1890 60 420 1035\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop3\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                       "
		+ "     \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28da9652\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2490 60 420 1685\"\n                        }\n                    ]\n                },\n                {\n                    "
		+ "\"metaName\": \"backdrop4\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4. NEDO GPU SOLVER\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Warp CUDA Graph solver.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n "
		+ "                           \"metaValue\": \"#2835b073\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3090 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n       "
		+ "                 },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28b0589c\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3690 60 1300 885\"\n                        }\n                    ]\n                }\n            ],\n            \"ports\": [\n                {\n                    \"portName"
		+ "\": \"cloth_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"clamp_l_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"clamp_r_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"ground_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_cloth\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],"
		+ "\n            \"compoundNodes\": [\n                {\n                    \"nodeName\": \"get_component_tag\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_int\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 200\"\n                        }\n              "
		+ "      ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_component_tag1\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 455\"\n                        }\n  "
		+ "                  ]\n                },\n                {\n                    \"nodeName\": \"to_int1\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 425\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame1\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 455\"\n                        }\n    "
		+ "                ]\n                },\n                {\n                    \"nodeName\": \"get_component_tag2\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 710\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_int2\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 650\"\n                        }\n         "
		+ "           ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame2\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 710\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_cloth\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_cloth\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                        "
		+ "    \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_pin_constraint\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_pin_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 200\"\n        "
		+ "                }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_attach_constraint\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_attach_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 535\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_attach_constraint1\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_attach_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \""
		+ "metaValue\": \"2540 940\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_collider\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"c0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 695\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\",\n              "
		+ "      \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 1345\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n                    \"nodeType\": \"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\"\n                        ],\n                        \"colliders\": [\n                            \"k0\"\n                        ],\n                        \"influences\": [],\n                        \"constraints\": [\n                            \"c0\",\n                            \"c1\",\n                            \"c2\"\n            "
		+ "            ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.k0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"met"
		+ "aValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c2:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constrai"
		+ "nt;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3140 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normal"
		+ "s\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeNa"
		+ "me\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 200\"\n                        }\n                    ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".cloth_geo\",\n                    \"target\": \"get_component_tag.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag.tag_indices\",\n                    \"target\": \"to_int.from\"\n                },\n                {\n                    \"source\": \"to_int.int\",\n                    \"target\": \"compute_on_frame.value_to_pull\""
		+ "\n                },\n                {\n                    \"source\": \".cloth_geo\",\n                    \"target\": \"get_component_tag1.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag1.tag_indices\",\n                    \"target\": \"to_int1.from\"\n                },\n                {\n                    \"source\": \"to_int1.int\",\n                    \"target\": \"compute_on_frame1.value_to_pull\"\n                },\n                {\n                    \"source\": \".cloth_geo\",\n                    \"target\": \"get_component_tag2.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag2.tag_indices\",\n                    \"target\": \"to_int2.from\"\n                },\n                {\n                    \"source\": \"to_int2.int\",\n                    \"target"
		+ "\": \"compute_on_frame2.value_to_pull\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"nedo_pin_constraint.vertex_indices\"\n                },\n                {\n                    \"source\": \"compute_on_frame1.cached_value\",\n                    \"target\": \"nedo_attach_constraint.vertex_indices\"\n                },\n                {\n                    \"source\": \".clamp_l_geo\",\n                    \"target\": \"nedo_attach_constraint.target_geometry\"\n                },\n                {\n                    \"source\": \"compute_on_frame2.cached_value\",\n                    \"target\": \"nedo_attach_constraint1.vertex_indices\"\n                },\n                {\n                    \"source\": \".clamp_r_geo\",\n                    \"target\": \"nedo_attach_constraint1"
		+ ".target_geometry\"\n                },\n                {\n                    \"source\": \".cloth_geo\",\n                    \"target\": \"make_nedo_cloth.geometry.m0\"\n                },\n                {\n                    \"source\": \".ground_geo\",\n                    \"target\": \"make_nedo_collider.geometry.c0\"\n                },\n                {\n                    \"source\": \"make_nedo_cloth.cloth_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"make_nedo_collider.collider\",\n                    \"target\": \"simulate_nedo.colliders.k0\"\n                },\n                {\n                    \"source\": \"nedo_pin_constraint.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c0\"\n                },\n                {\n                    "
		+ "\"source\": \"nedo_attach_constraint.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c1\"\n                },\n                {\n                    \"source\": \"nedo_attach_constraint1.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c2\"\n                },\n                {\n                    \"source\": \"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get_from_array.array\"\n                },\n                {\n                    \"source\": \"get_from_array.value\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\",\n    "
		+ "                \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat.standard_surface\",\n                    \"target\": \"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n                    \"target\": \".out_cloth\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"get_component_tag.tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_pin_top_tag\"\n                },\n                {\n                    \"valueName\": \"get_component_tag1.tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_grab_left_tag\"\n                },\n                {\n           "
		+ "         \"valueName\": \"get_component_tag2.tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_grab_right_tag\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.stretch_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"20f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.area_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"30f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.enable_tearing\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"true\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.tear_stretch\",\n                    \"valueType\": "
		+ "\"float\",\n                    \"value\": \"1.15999997f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"800f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint.damping_ratio\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.5f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint1.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"800f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint1.damping_ratio\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.5f\"\n                },\n      "
		+ "          {\n                    \"valueName\": \"nedo_solver_settings.iterations\",\n                    \"valueType\": \"int\",\n                    \"value\": \"12L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.5f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.920000017f\",\n                        \"y\": \"0.680000007f\",\n                        \"z\": \"0.18000"
		+ "0007f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.419999987f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                }\n            ],\n            \"rese"
		+ "rvedNodeNames\": [\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    \"name\": \"output\"\n                },\n                {\n                    \"name\": \"output1\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.2.0.8\",\n                \"NeDO\": \"1.0.0\",\n                \"bif\": \"3.2.0.8\",\n                \"simulation\": \"3.2.0.8\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.2.0.8-202606111256-3f35fd9";
	setAttr -k on ".cloth_geo";
	setAttr -k on ".clamp_l_geo";
	setAttr -k on ".clamp_r_geo";
	setAttr -k on ".ground_geo";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "7C379162-4351-F163-BD43-489287086A84";
	setAttr -s 5 ".lnk";
	setAttr -s 5 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderSettings";
	rename -uid "8044FDC4-4894-E44A-4642-07BFA39FD037";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".asp" -type "string" "UsdDefaultRenderSettings,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "54F253C7-49BC-B3A8-E87B-E598CA7B088A";
createNode displayLayer -n "defaultLayer";
	rename -uid "C33C6346-4530-B721-E7E1-7E9FD9CDD80B";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "F35F26DA-4B3E-9830-B4B6-EEBCE1FCBE1C";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "8691AF87-4363-5004-5557-279B8D1B7403";
	setAttr ".g" yes;
createNode standardSurface -n "ground_mat";
	rename -uid "5C310402-44F9-F655-F7A0-B88AB89A6578";
	setAttr ".bc" -type "float3" 0.25 0.27000001 0.31 ;
	setAttr ".sr" 0.55000001192092896;
createNode shadingEngine -n "ground_matSG";
	rename -uid "B111931B-429E-7438-35FD-8DB6B2A6D73C";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo1";
	rename -uid "6CAA7521-49AD-9239-D1FB-8B86D76A5D4A";
createNode standardSurface -n "clamp_left_mat";
	rename -uid "600C8B57-4ACB-5738-1049-4E95C86342A7";
	setAttr ".bc" -type "float3" 0.86000001 0.25999999 0.23999999 ;
	setAttr ".sr" 0.34999999403953552;
createNode shadingEngine -n "clamp_left_matSG";
	rename -uid "351CFE75-4E27-5895-62CE-1B9F2A50B111";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo2";
	rename -uid "E914F24F-4C5F-5FC9-27D5-FDBDF18BFD31";
createNode standardSurface -n "clamp_right_mat";
	rename -uid "F13839C9-49E5-F652-0A06-739A41C07B0F";
	setAttr ".bc" -type "float3" 0.22 0.63999999 0.89999998 ;
	setAttr ".sr" 0.34999999403953552;
createNode shadingEngine -n "clamp_right_matSG";
	rename -uid "BCC042BC-4BC9-D89D-4A1A-56B30C9FA15C";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo3";
	rename -uid "C479AFB5-4EBD-73C8-B09C-21825DCA86DC";
createNode polyPlane -n "polyPlane1";
	rename -uid "AF8AC7D7-4EFA-88E2-B98B-65905DFCEEEB";
	setAttr ".ax" -type "double3" 0 0 1 ;
	setAttr ".w" 120;
	setAttr ".h" 140;
	setAttr ".sw" 28;
	setAttr ".sh" 32;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "DD8A67A4-4F6C-A694-0C93-958EA873FFA9";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 0 100 0 1;
createNode polyCube -n "polyCube1";
	rename -uid "D9BF348A-4377-6C14-DFE9-08A67EB6346E";
	setAttr ".w" 34;
	setAttr ".h" 16;
	setAttr ".d" 10;
createNode transformGeometry -n "transformGeometry2";
	rename -uid "D82C0550-4B96-C5F5-255D-A3BED143DD86";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 -42 36 0 1;
createNode animCurveTL -n "left_pull_clamp_translateX";
	rename -uid "FF719BC1-4F46-5245-6806-43A96960A206";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 0 10 0 80 -95;
createNode animCurveTL -n "left_pull_clamp_translateY";
	rename -uid "C01ACAFE-4637-2C23-ED71-DD8163AB32E4";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 0 10 0 80 -18;
createNode polyCube -n "polyCube2";
	rename -uid "5F557037-4285-2A08-9803-17B63CB173F0";
	setAttr ".w" 34;
	setAttr ".h" 16;
	setAttr ".d" 10;
createNode transformGeometry -n "transformGeometry3";
	rename -uid "783BCA92-4E61-3ED6-265E-998BF629A3B3";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 42 36 0 1;
createNode animCurveTL -n "right_pull_clamp_translateX";
	rename -uid "7E3AEEC5-4410-1C15-753C-B39A2C139004";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 0 10 0 80 95;
createNode animCurveTL -n "right_pull_clamp_translateY";
	rename -uid "2CFAE31F-48E4-E4F0-4676-B8A35024C46E";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 0 10 0 80 -18;
createNode polyPlane -n "polyPlane2";
	rename -uid "B4BE305E-4825-338E-1942-FA938A72828F";
	setAttr ".w" 460;
	setAttr ".h" 320;
	setAttr ".sw" 4;
	setAttr ".sh" 4;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "24632314-4571-A217-7FE9-46B909DBB9B1";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "35B3E1F1-4B14-C555-8108-088ADFF8A163";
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
	setAttr -s 5 ".st";
select -ne :renderGlobalsList1;
select -ne :defaultShaderList1;
	setAttr -s 9 ".s";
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
connectAttr "transformGeometry1.og" "cloth_banner_inShape.i";
connectAttr "left_pull_clamp_translateX.o" "left_pull_clamp.tx";
connectAttr "left_pull_clamp_translateY.o" "left_pull_clamp.ty";
connectAttr "transformGeometry2.og" "left_pull_clampShape.i";
connectAttr "right_pull_clamp_translateX.o" "right_pull_clamp.tx";
connectAttr "right_pull_clamp_translateY.o" "right_pull_clamp.ty";
connectAttr "transformGeometry3.og" "right_pull_clampShape.i";
connectAttr "polyPlane2.out" "ground_planeShape.i";
connectAttr ":time1.o" "nedo_tear_pull_graphShape.Simulation__time";
connectAttr "cloth_banner_inShape.w" "nedo_tear_pull_graphShape.cloth_geo";
connectAttr "left_pull_clampShape.w" "nedo_tear_pull_graphShape.clamp_l_geo";
connectAttr "right_pull_clampShape.w" "nedo_tear_pull_graphShape.clamp_r_geo";
connectAttr "ground_planeShape.w" "nedo_tear_pull_graphShape.ground_geo";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "ground_matSG.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "clamp_left_matSG.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "clamp_right_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "ground_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "clamp_left_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "clamp_right_matSG.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "ground_mat.oc" "ground_matSG.ss";
connectAttr "ground_planeShape.iog" "ground_matSG.dsm" -na;
connectAttr "ground_matSG.msg" "materialInfo1.sg";
connectAttr "clamp_left_mat.oc" "clamp_left_matSG.ss";
connectAttr "left_pull_clampShape.iog" "clamp_left_matSG.dsm" -na;
connectAttr "clamp_left_matSG.msg" "materialInfo2.sg";
connectAttr "clamp_right_mat.oc" "clamp_right_matSG.ss";
connectAttr "right_pull_clampShape.iog" "clamp_right_matSG.dsm" -na;
connectAttr "clamp_right_matSG.msg" "materialInfo3.sg";
connectAttr "polyPlane1.out" "transformGeometry1.ig";
connectAttr "polyCube1.out" "transformGeometry2.ig";
connectAttr "polyCube2.out" "transformGeometry3.ig";
connectAttr "ground_matSG.pa" ":renderPartition.st" -na;
connectAttr "clamp_left_matSG.pa" ":renderPartition.st" -na;
connectAttr "clamp_right_matSG.pa" ":renderPartition.st" -na;
connectAttr "ground_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "clamp_left_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "clamp_right_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "cloth_banner_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_tear_pull_graphShape.iog" ":initialShadingGroup.dsm" -na;
// End of 16_cloth_tear_pull_apart.ma
