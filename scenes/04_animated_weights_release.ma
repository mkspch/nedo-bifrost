//Maya ASCII 2027 scene
//Name: 04_animated_weights_release.ma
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
fileInfo "UUID" "DA6829C2-44A9-987F-9A83-CDBA9F9B241E";
createNode transform -s -n "persp";
	rename -uid "63EF4C9C-4E5F-8F2D-40F1-C9A9EA9B16AE";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 95 270 ;
	setAttr ".r" -type "double3" -5.7105931374996342 0 0 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "C78B2C3B-4471-8150-837A-C298F2A81880";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "D26A8410-4D70-B3EC-C0D5-61922CED2A7D";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "D6A275E8-45B6-60E6-D3BB-0CA80E75FB88";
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
	rename -uid "58EF0220-40A8-4B07-E4EB-B493A164320B";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "4F5ECB05-4ACA-6C89-EB13-878816CFD081";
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
	rename -uid "7190CA41-4E8E-403A-B855-3EAFB9807DB0";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "C2D1C07C-481C-B165-CD4F-CDAC0ACF809A";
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
	rename -uid "89FE4A47-4464-7364-F13A-6A98C66B2BE1";
createNode transform -n "curtain_left_in" -p "inputs_grp";
	rename -uid "8BB706A5-4441-5DA1-6E73-6F9FBD1105DC";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" -30.5 75 0 ;
	setAttr ".sp" -type "double3" -30.5 75 0 ;
createNode mesh -n "curtain_left_inShape" -p "curtain_left_in";
	rename -uid "9DB92CAF-477F-B960-14A4-13A7FAB348E9";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".gtag[0].gtagnm" -type "string" "top_pins";
	setAttr ".gtag[0].gtagcmp" -type "componentList" 1 "vtx[360:374]";
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "curtain_right_in" -p "inputs_grp";
	rename -uid "34D4978B-4C63-9841-91E0-2FA17DA9D519";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 30.5 75 0 ;
	setAttr ".sp" -type "double3" 30.5 75 0 ;
createNode mesh -n "curtain_right_inShape" -p "curtain_right_in";
	rename -uid "67C7E4D0-4259-4C82-83F6-06BCAE6538C1";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".gtag[0].gtagnm" -type "string" "top_pins";
	setAttr ".gtag[0].gtagcmp" -type "componentList" 1 "vtx[360:374]";
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "colliders_grp";
	rename -uid "B424336C-4527-74A5-CA07-99B734489802";
createNode transform -n "unzip_trigger_viz" -p "colliders_grp";
	rename -uid "592E14D2-4E89-2823-933F-18A2436D70E7";
createNode mesh -n "unzip_trigger_vizShape" -p "unzip_trigger_viz";
	rename -uid "7623DE5E-4937-F9A5-2FEE-02847CEF8433";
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
	rename -uid "E232F8B7-4214-BF3F-869A-E1BD14CED871";
createNode mesh -n "ground_planeShape" -p "ground_plane";
	rename -uid "6145C543-4700-BF70-D79D-4CA823194AEF";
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
	rename -uid "709296E2-4E92-3CC0-C17A-B4A55224767B";
createNode transform -n "nedo_animated_weights_graph" -p "sim_grp";
	rename -uid "4D24D82D-42C1-ED7E-F41C-09A5F8EDE10E";
createNode bifrostGraphShape -n "nedo_animated_weights_graphShape" -p "nedo_animated_weights_graph";
	rename -uid "E13E50E9-4729-5EBB-5D9F-99842F1EE49E";
	addAttr -r false -ci true -k true -sn "left_geo" -ln "left_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "right_geo" -ln "right_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "ground_geo" -ln "ground_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "trigger_y" -ln "trigger_y" -at "float";
	addAttr -w false -ci true -sn "out_left" -ln "out_left" -dt "bifData";
	addAttr -w false -ci true -sn "out_right" -ln "out_right" -dt "bifData";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"left_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"right_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"ground_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"trigger_y\"\n                                                }\n                           "
		+ "                 ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"0 796\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n                            \"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n     "
		+ "                                       \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_left\"\n                                                },\n                                                {\n                                                    \"metaName\": \"out_right\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5610 796\"\n                                        }\n                                    ]\n                                },\n        "
		+ "                        {\n                                    \"metaName\": \"output1\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\"\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5610 796\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n             "
		+ "           {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"04 - ANIMATED CONSTRAINT WEIGHTS (UNZIP SEAM + PIN RELEASE)\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"An animated trigger sweeps down the Silk curtain (f=15..55) unzipping `nedo_stitch_constraint.weights` (1 -> 0),\\nthen releases all top pins at frame 70 via `nedo_pin_constraint.weights` (1 -> 0) \\u2014 100% inside CUDA Graph!\"\n         "
		+ "               },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop1\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaN"
		+ "ame\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1. FRAME-1 PREP & CACHING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Computes per-stitch & per-pin 0..1 weights every frame on the GPU without rebuilding CUDA Graph.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#283898a8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 1740 "
		+ "1065\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop2\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2. SOURCES & COLLIDERS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n               "
		+ "         },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2330 60 420 1035\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop3\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\""
		+ ": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28da9652\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2930 60 420 1545\"\n                  "
		+ "      }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop4\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4. NEDO GPU SOLVER\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Warp CUDA Graph solver.\"\n                        },\n                        {\n                   "
		+ "         \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2835b073\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3530 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"st"
		+ "ring\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28b0589c\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4130 60 1300 1635\"\n                        }\n                    ]\n                }\n"
		+ "            ],\n            \"ports\": [\n                {\n                    \"portName\": \"left_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"right_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"ground_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"trigger_y\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"float\"\n                },\n                {\n                    \"portName\": \"out_left\",\n                    \"portDirection\": \"output"
		+ "\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_right\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],\n            \"compoundNodes\": [\n                {\n                    \"nodeName\": \"make_nedo_cloth\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_cloth\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\",\n                            \"m1\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"m"
		+ "etaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:geometry.m1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2380 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_collider\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                       "
		+ "     \"c0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2380 695\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_pin_constraint\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_pin_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2980 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_pin_constra"
		+ "int1\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_pin_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2980 535\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_stitch_constraint\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_stitch_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2980 870\"\n                        }\n                    ]\n                },\n                {\n                    \"n"
		+ "odeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2980 1205\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n                    \"nodeType\": \"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\"\n                        ],\n                        \"colliders\": [\n                            \"k0\"\n                        ],\n                        \"influences\": [],\n                        \"constrain"
		+ "ts\": [\n                            \"c0\",\n                            \"c1\",\n                            \"c2\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.k0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"po"
		+ "rtMetadata:constraints.c0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c2:quick_create\",\n                            \"metaType\": \"s"
		+ "tring\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3580 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 200\"\n            "
		+ "            }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array1\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"resize_array\",\n                    \"nodeType\": \"Core::Array::resize_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 200\"\n                        "
		+ "}\n                    ]\n                },\n                {\n                    \"nodeName\": \"less\",\n                    \"nodeType\": \"Core::Logic::less\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_float\",\n                    \"nodeType\": \"Core::Type_Conversion::to_float\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 680\"\n                        }\n                    ]\n      "
		+ "          },\n                {\n                    \"nodeName\": \"time\",\n                    \"nodeType\": \"Core::Time::time\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"less1\",\n                    \"nodeType\": \"Core::Logic::less\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 905\"\n                        }\n                    ]\n                },\n                {\n                 "
		+ "   \"nodeName\": \"to_float1\",\n                    \"nodeType\": \"Core::Type_Conversion::to_float\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"resize_array1\",\n                    \"nodeType\": \"Core::Array::resize_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 425\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeNam"
		+ "e\": \"get_component_tag\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 425\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_int\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 680\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": "
		+ "\"compute_on_frame\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1780 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_component_tag1\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 680\"\n                        }\n                    ]\n                },\n                {\n                    \""
		+ "nodeName\": \"to_int1\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 905\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame1\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1780 455\"\n                        }\n                    ]\n                },\n                {\n                    \"n"
		+ "odeName\": \"update_mesh_normals\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 455\"\n                        }\n                    ]\n                },\n                "
		+ "{\n                    \"nodeName\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5060 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals1\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 950\"\n                        }\n                    ]\n                },"
		+ "\n                {\n                    \"nodeName\": \"standard_surface_mat1\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 1205\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material1\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5060 535\"\n                        }\n              "
		+ "      ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".trigger_y\",\n                    \"target\": \"resize_array.default\"\n                },\n                {\n                    \"source\": \"resize_array.resized\",\n                    \"target\": \"less.second\"\n                },\n                {\n                    \"source\": \"less.output\",\n                    \"target\": \"to_float.from\"\n                },\n                {\n                    \"source\": \"time.frame\",\n                    \"target\": \"less1.first\"\n                },\n                {\n                    \"source\": \"less1.output\",\n                    \"target\": \"to_float1.from\"\n                },\n                {\n                    \"source\": \"to_float1.float\",\n                    \"target\": \"resiz"
		+ "e_array1.default\"\n                },\n                {\n                    \"source\": \".left_geo\",\n                    \"target\": \"get_component_tag.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag.tag_indices\",\n                    \"target\": \"to_int.from\"\n                },\n                {\n                    \"source\": \"to_int.int\",\n                    \"target\": \"compute_on_frame.value_to_pull\"\n                },\n                {\n                    \"source\": \".right_geo\",\n                    \"target\": \"get_component_tag1.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag1.tag_indices\",\n                    \"target\": \"to_int1.from\"\n                },\n                {\n                    \"source\": \"to_int1.int\",\n                 "
		+ "   \"target\": \"compute_on_frame1.value_to_pull\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"nedo_pin_constraint.vertex_indices\"\n                },\n                {\n                    \"source\": \"resize_array1.resized\",\n                    \"target\": \"nedo_pin_constraint.weights\"\n                },\n                {\n                    \"source\": \"compute_on_frame1.cached_value\",\n                    \"target\": \"nedo_pin_constraint1.vertex_indices\"\n                },\n                {\n                    \"source\": \"resize_array1.resized\",\n                    \"target\": \"nedo_pin_constraint1.weights\"\n                },\n                {\n                    \"source\": \"to_float.float\",\n                    \"target\": \"nedo_stitch_constraint.weights\""
		+ "\n                },\n                {\n                    \"source\": \".left_geo\",\n                    \"target\": \"make_nedo_cloth.geometry.m0\"\n                },\n                {\n                    \"source\": \".right_geo\",\n                    \"target\": \"make_nedo_cloth.geometry.m1\"\n                },\n                {\n                    \"source\": \".ground_geo\",\n                    \"target\": \"make_nedo_collider.geometry.c0\"\n                },\n                {\n                    \"source\": \"make_nedo_cloth.cloth_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"make_nedo_collider.collider\",\n                    \"target\": \"simulate_nedo.colliders.k0\"\n                },\n                {\n                    \"source\": \"nedo_pin_constraint.constr"
		+ "aint\",\n                    \"target\": \"simulate_nedo.constraints.c0\"\n                },\n                {\n                    \"source\": \"nedo_pin_constraint1.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c1\"\n                },\n                {\n                    \"source\": \"nedo_stitch_constraint.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c2\"\n                },\n                {\n                    \"source\": \"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get_from_array.array\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get"
		+ "_from_array1.array\"\n                },\n                {\n                    \"source\": \"get_from_array.value\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\",\n                    \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat.standard_surface\",\n                    \"target\": \"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n                    \"target\": \".out_left\"\n                },\n                {\n                    \"source\": \"get_from_array1.value\",\n                    \"target\": \"update_mesh_normals1.mesh\"\n                },\n                {\n           "
		+ "         \"source\": \"update_mesh_normals1.out_mesh\",\n                    \"target\": \"assign_material1.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat1.standard_surface\",\n                    \"target\": \"assign_material1.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material1.out_geometry\",\n                    \"target\": \".out_right\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"make_nedo_cloth.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0799999982f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.stretch_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\""
		+ ": \"8f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.area_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"15f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.bend_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.000199999995f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.300000012f\"\n                },\n                {\n                    \"valueName\": \"nedo_pin_constraint1.source_index\",\n                    \"valueType\": \"int\",\n                    \"value\": \"1L\"\n                },\n                {\n                    \"valueName\": \"nedo_st"
		+ "itch_constraint.vertex_indices\",\n                    \"valueType\": \"array<int>\",\n                    \"value\": [\n                        \"14L\",\n                        \"375L\",\n                        \"29L\",\n                        \"390L\",\n                        \"44L\",\n                        \"405L\",\n                        \"59L\",\n                        \"420L\",\n                        \"74L\",\n                        \"435L\",\n                        \"89L\",\n                        \"450L\",\n                        \"104L\",\n                        \"465L\",\n                        \"119L\",\n                        \"480L\",\n                        \"134L\",\n                        \"495L\",\n                        \"149L\",\n                        \"510L\",\n                        \"164L\",\n                        \"525L\",\n               "
		+ "         \"179L\",\n                        \"540L\",\n                        \"194L\",\n                        \"555L\",\n                        \"209L\",\n                        \"570L\",\n                        \"224L\",\n                        \"585L\",\n                        \"239L\",\n                        \"600L\",\n                        \"254L\",\n                        \"615L\",\n                        \"269L\",\n                        \"630L\",\n                        \"284L\",\n                        \"645L\",\n                        \"299L\",\n                        \"660L\",\n                        \"314L\",\n                        \"675L\",\n                        \"329L\",\n                        \"690L\",\n                        \"344L\",\n                        \"705L\",\n                        \"359L\",\n                        \"720L\",\n     "
		+ "                   \"374L\",\n                        \"735L\"\n                    ]\n                },\n                {\n                    \"valueName\": \"nedo_stitch_constraint.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"50f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.iterations\",\n                    \"valueType\": \"int\",\n                    \"value\": \"12L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1.5f\"\n                },\n                {\n                    \"valueName\": \"get_from_array1.index\",\n                    \"valueType\": \"long\",\n                    \"value\": \"1\"\n                },\n             "
		+ "   {\n                    \"valueName\": \"resize_array.new_size\",\n                    \"valueType\": \"long\",\n                    \"value\": \"25\"\n                },\n                {\n                    \"valueName\": \"less.first\",\n                    \"valueType\": \"array<float>\",\n                    \"value\": [\n                        \"20f\",\n                        \"24.5830002f\",\n                        \"29.1669998f\",\n                        \"33.75f\",\n                        \"38.3330002f\",\n                        \"42.9169998f\",\n                        \"47.5f\",\n                        \"52.0830002f\",\n                        \"56.6669998f\",\n                        \"61.25f\",\n                        \"65.8330002f\",\n                        \"70.4169998f\",\n                        \"75f\",\n                        \"79.5830002f\",\n           "
		+ "             \"84.1669998f\",\n                        \"88.75f\",\n                        \"93.3330002f\",\n                        \"97.9169998f\",\n                        \"102.5f\",\n                        \"107.083f\",\n                        \"111.667f\",\n                        \"116.25f\",\n                        \"120.833f\",\n                        \"125.417f\",\n                        \"130f\"\n                    ]\n                },\n                {\n                    \"valueName\": \"less1.second\",\n                    \"valueType\": \"float\",\n                    \"value\": \"70f\"\n                },\n                {\n                    \"valueName\": \"resize_array1.new_size\",\n                    \"valueType\": \"long\",\n                    \"value\": \"1\"\n                },\n                {\n                    \"valueName\": \"get_component_tag"
		+ ".tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_top_pins_tag\"\n                },\n                {\n                    \"valueName\": \"get_component_tag1.tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_top_pins_tag\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.850000024f\",\n                        \"y\": \"0.300000012f\",\n                        \"z\": \"0.449999988f\"\n                    }\n                },"
		+ "\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.400000006f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.base"
		+ "\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.280000001f\",\n                        \"y\": \"0.560000002f\",\n                        \"z\": \"0.850000024f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n           "
		+ "     {\n                    \"valueName\": \"standard_surface_mat1.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.400000006f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                }\n            ],\n            \"reservedNodeNames\": [\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    \"name\": \"output\"\n                },\n                {\n                    \"name\": \"output1\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.2.0.8\",\n                \"NeDO\": \"1.0.0\",\n                \"bif\": \"3.2.0.8\",\n                \"simulation"
		+ "\": \"3.2.0.8\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.2.0.8-202606111256-3f35fd9";
	setAttr -k on ".left_geo";
	setAttr -k on ".right_geo";
	setAttr -k on ".ground_geo";
	setAttr -k on ".trigger_y";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "7443DCFC-4E1B-D647-9563-0493A9720713";
	setAttr -s 4 ".lnk";
	setAttr -s 4 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderSettings";
	rename -uid "23FB7FCA-41B4-A11D-298E-68B155BD4E53";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".asp" -type "string" "UsdDefaultRenderSettings,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "034CD5B6-45FA-BF82-D190-91AC16016C68";
createNode displayLayer -n "defaultLayer";
	rename -uid "7D532964-42BD-57C7-476F-36B2AA35C5F2";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "1060E82C-4A2E-4DF4-412C-96920BDC5959";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "5050831D-48D3-ABB9-CECB-8EBC46C664B8";
	setAttr ".g" yes;
createNode standardSurface -n "ground_mat";
	rename -uid "E2BD2C7B-4A6C-283A-D1AA-DB9E3B9A1131";
	setAttr ".bc" -type "float3" 0.28 0.30000001 0.34 ;
	setAttr ".sr" 0.60000002384185791;
createNode shadingEngine -n "ground_matSG";
	rename -uid "973D4BA4-4CAD-F340-122E-379C2B9C9858";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo1";
	rename -uid "E52B10A3-41B8-302E-4EB0-9CB0428E9DB6";
createNode standardSurface -n "trigger_mat";
	rename -uid "5C146B77-4F53-6CC7-41EB-E6BCCE557874";
	setAttr ".bc" -type "float3" 0.94999999 0.64999998 0.12 ;
	setAttr ".sr" 0.30000001192092896;
createNode shadingEngine -n "trigger_matSG";
	rename -uid "592EE49C-4177-B8E9-CF0C-54B693C108E1";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo2";
	rename -uid "AA48D7B7-4198-3210-7FC6-1AA75477778A";
createNode polyPlane -n "polyPlane1";
	rename -uid "8152303F-4592-1DCE-4C98-9CBA022D72D6";
	setAttr ".ax" -type "double3" 0 0 1 ;
	setAttr ".w" 60;
	setAttr ".h" 110;
	setAttr ".sw" 14;
	setAttr ".sh" 24;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "7545258F-448D-E45C-69D3-6492AF1741A2";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 -30.5 75 0 1;
createNode polyPlane -n "polyPlane2";
	rename -uid "85184C7D-4E09-A7E0-2454-5E8E553D0CC0";
	setAttr ".ax" -type "double3" 0 0 1 ;
	setAttr ".w" 60;
	setAttr ".h" 110;
	setAttr ".sw" 14;
	setAttr ".sh" 24;
createNode transformGeometry -n "transformGeometry2";
	rename -uid "F6005BAF-4081-98B5-08AE-3AA1FDECB378";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 30.5 75 0 1;
createNode polySphere -n "polySphere1";
	rename -uid "5EB08ED5-4114-D17F-35D1-9AA15313D7C4";
	setAttr ".r" 5;
	setAttr ".sa" 14;
	setAttr ".sh" 10;
createNode animCurveTL -n "unzip_trigger_viz_translateY";
	rename -uid "C12C4E64-4C3F-9D67-3C10-A5BC8C581B79";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 145 15 135 55 15;
createNode polyPlane -n "polyPlane3";
	rename -uid "876E1F97-4823-094C-D022-C78264B8B9AC";
	setAttr ".w" 350;
	setAttr ".h" 350;
	setAttr ".sw" 4;
	setAttr ".sh" 4;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "C5B50551-4F26-B68C-FC1A-07B8CF9CD3DC";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "2112F8A9-4410-9896-3F1C-00B0540FBF13";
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
	setAttr -s 4 ".st";
select -ne :renderGlobalsList1;
select -ne :defaultShaderList1;
	setAttr -s 8 ".s";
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
	setAttr -s 3 ".dsm";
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
connectAttr "transformGeometry1.og" "curtain_left_inShape.i";
connectAttr "transformGeometry2.og" "curtain_right_inShape.i";
connectAttr "unzip_trigger_viz_translateY.o" "unzip_trigger_viz.ty";
connectAttr "polySphere1.out" "unzip_trigger_vizShape.i";
connectAttr "polyPlane3.out" "ground_planeShape.i";
connectAttr ":time1.o" "nedo_animated_weights_graphShape.Simulation__time";
connectAttr "curtain_left_inShape.w" "nedo_animated_weights_graphShape.left_geo"
		;
connectAttr "curtain_right_inShape.w" "nedo_animated_weights_graphShape.right_geo"
		;
connectAttr "ground_planeShape.w" "nedo_animated_weights_graphShape.ground_geo";
connectAttr "unzip_trigger_viz.ty" "nedo_animated_weights_graphShape.trigger_y";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "ground_matSG.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "trigger_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "ground_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "trigger_matSG.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "ground_mat.oc" "ground_matSG.ss";
connectAttr "ground_planeShape.iog" "ground_matSG.dsm" -na;
connectAttr "ground_matSG.msg" "materialInfo1.sg";
connectAttr "trigger_mat.oc" "trigger_matSG.ss";
connectAttr "unzip_trigger_vizShape.iog" "trigger_matSG.dsm" -na;
connectAttr "trigger_matSG.msg" "materialInfo2.sg";
connectAttr "polyPlane1.out" "transformGeometry1.ig";
connectAttr "polyPlane2.out" "transformGeometry2.ig";
connectAttr "ground_matSG.pa" ":renderPartition.st" -na;
connectAttr "trigger_matSG.pa" ":renderPartition.st" -na;
connectAttr "ground_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "trigger_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "curtain_left_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "curtain_right_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_animated_weights_graphShape.iog" ":initialShadingGroup.dsm" -na
		;
// End of 04_animated_weights_release.ma
