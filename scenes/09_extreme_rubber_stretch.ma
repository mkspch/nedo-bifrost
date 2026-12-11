//Maya ASCII 2027 scene
//Name: 09_extreme_rubber_stretch.ma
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
fileInfo "UUID" "F21CD682-439F-EA97-329E-24A2C1C9934C";
createNode transform -s -n "persp";
	rename -uid "256A3D8D-4686-32A6-9039-D084D68DA7FD";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 45 95 250 ;
	setAttr ".r" -type "double3" -10.195991436453477 2.290610042638328 -1.0923248781612807e-12 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "67DA3BC1-4988-8AC8-9A1F-649F8CF4CA75";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "D73450BA-43B8-CA36-781A-E89B67CF5333";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "B88AC0C3-488E-A3FA-46CA-FDAD624D6EC4";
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
	rename -uid "52E360A2-4D60-EC4B-4A10-6E89B64651BD";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "C4EDC5F0-420B-16C1-F008-3BAAE896578E";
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
	rename -uid "5ECC43E0-4116-2A62-8E60-B4B161261856";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "04A729D0-44ED-3E21-4628-DBA201452316";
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
	rename -uid "D5A780A7-4796-8C7A-ABC4-DABC8E010C1F";
createNode transform -n "rubber_bar_in" -p "inputs_grp";
	rename -uid "DD11BCDE-4637-B875-8B8D-0D9F029149B5";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 0 50 0 ;
	setAttr ".sp" -type "double3" 0 50 0 ;
createNode mesh -n "rubber_bar_inShape" -p "rubber_bar_in";
	rename -uid "0D82E27C-458B-6436-CFFE-6AAD31316A12";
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
	rename -uid "B152F89A-40E5-8735-BE19-0CA1AB5FCA56";
createNode transform -n "left_clamp" -p "colliders_grp";
	rename -uid "92B5333E-4C16-DBDA-F13B-2F88E48768FC";
	setAttr ".t" -type "double3" -32 50 0 ;
createNode mesh -n "left_clampShape" -p "left_clamp";
	rename -uid "4C2492C7-4ADD-1A8B-A531-F08F0E59A996";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "right_clamp" -p "colliders_grp";
	rename -uid "58FAEB3B-4551-16D9-0FD4-ABA3594A0373";
	setAttr ".t" -type "double3" 32 50 0 ;
createNode mesh -n "right_clampShape" -p "right_clamp";
	rename -uid "FA2ECC9D-4BAA-B9DD-E65B-F780B001FAF9";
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
	rename -uid "F69A9120-422E-5C4E-E731-1EBD5ABFC80B";
createNode mesh -n "ground_planeShape" -p "ground_plane";
	rename -uid "325D6BE6-4C5F-8DD0-2C3F-8B886B4BE5FB";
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
	rename -uid "C940E5FD-4D41-0CC8-F651-A0A7D3784548";
createNode transform -n "nedo_rubber_stretch_graph" -p "sim_grp";
	rename -uid "A39A7F62-4DEC-9266-B596-FD8CF59E3755";
createNode bifrostGraphShape -n "nedo_rubber_stretch_graphShape" -p "nedo_rubber_stretch_graph";
	rename -uid "35A75123-43FE-85C1-7990-21A9B6ADF4E9";
	addAttr -r false -ci true -k true -sn "bar_geo" -ln "bar_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "l_clamp_geo" -ln "l_clamp_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "r_clamp_geo" -ln "r_clamp_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "ground_geo" -ln "ground_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -w false -ci true -sn "out_rubber" -ln "out_rubber" -dt "bifData";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"bar_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"l_clamp_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"r_clamp_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"ground_geo\"\n                                                }\n                        "
		+ "                    ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"0 676\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n                            \"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n  "
		+ "                                          \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_rubber\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 676\"\n                                        }\n                                    ]\n                                },\n                                {\n                                    \"metaName\": \"output1\",\n                                    \"metadata\": [\n                                   "
		+ "     {\n                                            \"metaName\": \"io_ports\"\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 676\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n"
		+ "                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"09 - EXTREME RUBBER TET STRETCH & DYNAMIC SNAP-BACK RELEASE\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"A Soft Rubber bar is clamped at both ends (`nedo_attach_constraint` with `max_distance = 6 cm`), stretched >2.6x its rest length,\\nthen released at frame 48 via animated `nedo_attach_constraint.weights` (1 -> 0) so it snaps back!\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                      "
		+ "      \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop1\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1. FRAME-1 PREP & CACHING\"\n                        },\n "
		+ "                       {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"`tetrahedralize_mesh` runs once on frame 1; release weight flips 1 -> 0 at frame 48 inside CUDA Graph.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#283898a8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 1300 840\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop2\",\n                    \"met"
		+ "adata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2. SOURCES & COLLIDERS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                       "
		+ "     \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1890 60 420 1035\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop3\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                     "
		+ "   },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28da9652\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2490 60 420 1350\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop4\",\n                    \"metadata\": [\n              "
		+ "          {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4. NEDO GPU SOLVER\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Warp CUDA Graph solver.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2835b073\"\n                        "
		+ "},\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3090 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n                        },\n                        {\n                            \"met"
		+ "aName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28b0589c\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3690 60 1300 885\"\n                        }\n                    ]\n                }\n            ],\n            \"ports\": [\n                {\n                    \"portName\": \"bar_geo\",\n                    \"portDirection\": \"input\",\n             "
		+ "       \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"l_clamp_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"r_clamp_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"ground_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_rubber\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],\n            \"compoundNodes\": [\n                {\n                    \"nodeNa"
		+ "me\": \"tetrahedralize_mesh\",\n                    \"nodeType\": \"Simulation::NeDO::tetrahedralize_mesh\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 200\"\n                        }\n                    ]\n                },\n                {\n           "
		+ "         \"nodeName\": \"make_nedo_tet\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 200\"\n                        }\n                    ]\n                },\n                {\n      "
		+ "              \"nodeName\": \"nedo_attach_constraint\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_attach_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_attach_constraint1\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_attach_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 605\"\n                        }\n                    ]\n          "
		+ "      },\n                {\n                    \"nodeName\": \"make_nedo_collider\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"c0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 695\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\",\n                    \"metadata\": [\n                        {\n                            \"metaNam"
		+ "e\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 1010\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n                    \"nodeType\": \"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\"\n                        ],\n                        \"colliders\": [\n                            \"k0\"\n                        ],\n                        \"influences\": [],\n                        \"constraints\": [\n                            \"c0\",\n                            \"c1\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                     "
		+ "       \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.k0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_con"
		+ "straint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3140 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n       "
		+ "             \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"time\",\n                    \"nodeType\": \"Core::Time::time\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 535\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"less\",\n                    \"nodeType\": \"Core::Logic::less\",\n                    \"metadata\": [\n                    "
		+ "    {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_float\",\n                    \"nodeType\": \"Core::Type_Conversion::to_float\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 425\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"resize_array\",\n                    \"nodeType\": \"Core::Array::resize_array\",\n                    \"metadata\": [\n                        {\n         "
		+ "                   \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 650\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n           "
		+ "             {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 200\"\n                        }\n                    ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".bar_geo\",\n                    \"target\": \"tetrahedralize_mesh.mesh\"\n            "
		+ "    },\n                {\n                    \"source\": \"tetrahedralize_mesh.out_mesh\",\n                    \"target\": \"compute_on_frame.value_to_pull\"\n                },\n                {\n                    \"source\": \"time.frame\",\n                    \"target\": \"less.first\"\n                },\n                {\n                    \"source\": \"less.output\",\n                    \"target\": \"to_float.from\"\n                },\n                {\n                    \"source\": \"to_float.float\",\n                    \"target\": \"resize_array.default\"\n                },\n                {\n                    \"source\": \".l_clamp_geo\",\n                    \"target\": \"nedo_attach_constraint.target_geometry\"\n                },\n                {\n                    \"source\": \".r_clamp_geo\",\n                    \"target\": \"nedo_attach_constraint"
		+ "1.target_geometry\"\n                },\n                {\n                    \"source\": \"resize_array.resized\",\n                    \"target\": \"nedo_attach_constraint1.weights\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"make_nedo_tet.geometry.m0\"\n                },\n                {\n                    \"source\": \".ground_geo\",\n                    \"target\": \"make_nedo_collider.geometry.c0\"\n                },\n                {\n                    \"source\": \"make_nedo_tet.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"make_nedo_collider.collider\",\n                    \"target\": \"simulate_nedo.colliders.k0\"\n                },\n                {\n             "
		+ "       \"source\": \"nedo_attach_constraint.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c0\"\n                },\n                {\n                    \"source\": \"nedo_attach_constraint1.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c1\"\n                },\n                {\n                    \"source\": \"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.tet_mesh\",\n                    \"target\": \"get_from_array.array\"\n                },\n                {\n                    \"source\": \"get_from_array.value\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\","
		+ "\n                    \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat.standard_surface\",\n                    \"target\": \"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n                    \"target\": \".out_rubber\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"tetrahedralize_mesh.mode\",\n                    \"valueType\": \"string\",\n                    \"value\": \"VoxelCage\"\n                },\n                {\n                    \"valueName\": \"tetrahedralize_mesh.tet_size_ratio\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0799999982f\"\n                },\n                {\n    "
		+ "                \"valueName\": \"tetrahedralize_mesh.voxel_size\",\n                    \"valueType\": \"float\",\n                    \"value\": \"5f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"500f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"10000f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.699999988f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint.stiffness\",\n                    \"valueType\": \"float\","
		+ "\n                    \"value\": \"25000f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint.max_distance\",\n                    \"valueType\": \"float\",\n                    \"value\": \"6f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint.target_domain\",\n                    \"valueType\": \"string\",\n                    \"value\": \"tet\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint1.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"25000f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint1.max_distance\",\n                    \"valueType\": \"float\",\n                    \"value\": \"6f\"\n                },\n                {\n  "
		+ "                  \"valueName\": \"nedo_attach_constraint1.target_domain\",\n                    \"valueType\": \"string\",\n                    \"value\": \"tet\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.substeps\",\n                    \"valueType\": \"int\",\n                    \"value\": \"12L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.iterations\",\n                    \"valueType\": \"int\",\n                    \"value\": \"15L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.400000006f\"\n                },\n                {\n                    \"valueName\": \"less.second\",\n                    \"valueType\": \"float\","
		+ "\n                    \"value\": \"48f\"\n                },\n                {\n                    \"valueName\": \"resize_array.new_size\",\n                    \"valueType\": \"long\",\n                    \"value\": \"1\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.949999988f\",\n                        \"y\": \"0.419999987f\",\n                        \"z\": \"0.119999997f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\""
		+ ",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.300000012f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                }\n            ],\n            \"reservedNodeNames\": [\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    "
		+ "\"name\": \"output\"\n                },\n                {\n                    \"name\": \"output1\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.2.0.8\",\n                \"NeDO\": \"1.0.0\",\n                \"bif\": \"3.2.0.8\",\n                \"simulation\": \"3.2.0.8\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.2.0.8-202606111256-3f35fd9";
	setAttr -k on ".bar_geo";
	setAttr -k on ".l_clamp_geo";
	setAttr -k on ".r_clamp_geo";
	setAttr -k on ".ground_geo";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "B031E7EB-44A8-92E3-DC08-F3B5ADC6BDFC";
	setAttr -s 3 ".lnk";
	setAttr -s 3 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderSettings";
	rename -uid "AE41A4DC-448C-CC08-8C65-32B2B3E2F09E";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".asp" -type "string" "UsdDefaultRenderSettings,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "7A22F30A-44A2-2159-844A-C0AC80AE5140";
createNode displayLayer -n "defaultLayer";
	rename -uid "36391DEC-4568-779F-5EA7-37AA2177C98A";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "49AB69FF-4205-09F2-92A2-B98263846F18";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "01722CFF-4BED-C49B-A492-2CBEC17C14DB";
	setAttr ".g" yes;
createNode standardSurface -n "clamp_mat";
	rename -uid "B110BD45-452B-F667-ACBA-128CA52DD80B";
	setAttr ".bc" -type "float3" 0.25 0.27000001 0.30000001 ;
	setAttr ".sr" 0.34999999403953552;
createNode shadingEngine -n "clamp_matSG";
	rename -uid "A6D48170-4988-0184-758E-B19958DA897E";
	setAttr ".ihi" 0;
	setAttr -s 3 ".dsm";
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo1";
	rename -uid "F18051EB-4E2B-E85E-628D-F796DFCEC99C";
createNode polyCube -n "polyCube1";
	rename -uid "1AD383A2-4F75-68CF-D843-E7BC8A55B8BC";
	setAttr ".w" 60;
	setAttr ".h" 14;
	setAttr ".d" 14;
	setAttr ".sw" 12;
	setAttr ".sh" 3;
	setAttr ".sd" 3;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "949153F5-4383-D49F-2BC7-0E9D3401FBD6";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 0 50 0 1;
createNode polyCube -n "polyCube2";
	rename -uid "0625C37A-452A-750F-7303-36B3DA162C47";
	setAttr ".w" 6;
	setAttr ".h" 22;
	setAttr ".d" 22;
createNode polyCube -n "polyCube3";
	rename -uid "A54E2B6A-4140-B6E9-8384-45B6BE17D697";
	setAttr ".w" 6;
	setAttr ".h" 22;
	setAttr ".d" 22;
createNode animCurveTL -n "right_clamp_translateX";
	rename -uid "85C9077D-47EB-09FA-A8FE-54A0DA001B0B";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 32 45 135 120 135;
createNode polyPlane -n "polyPlane1";
	rename -uid "102D6420-4A41-E4C1-83F2-8987F98DF784";
	setAttr ".w" 400;
	setAttr ".h" 400;
	setAttr ".sw" 4;
	setAttr ".sh" 4;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "53E5E057-4AFE-FBBC-3B55-808915DFF3FA";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "8D0DF9C2-432F-2696-99F9-C8BB93CC47F1";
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
connectAttr "transformGeometry1.og" "rubber_bar_inShape.i";
connectAttr "polyCube2.out" "left_clampShape.i";
connectAttr "right_clamp_translateX.o" "right_clamp.tx";
connectAttr "polyCube3.out" "right_clampShape.i";
connectAttr "polyPlane1.out" "ground_planeShape.i";
connectAttr ":time1.o" "nedo_rubber_stretch_graphShape.Simulation__time";
connectAttr "rubber_bar_inShape.w" "nedo_rubber_stretch_graphShape.bar_geo";
connectAttr "left_clampShape.w" "nedo_rubber_stretch_graphShape.l_clamp_geo";
connectAttr "right_clampShape.w" "nedo_rubber_stretch_graphShape.r_clamp_geo";
connectAttr "ground_planeShape.w" "nedo_rubber_stretch_graphShape.ground_geo";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "clamp_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "clamp_matSG.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "clamp_mat.oc" "clamp_matSG.ss";
connectAttr "left_clampShape.iog" "clamp_matSG.dsm" -na;
connectAttr "right_clampShape.iog" "clamp_matSG.dsm" -na;
connectAttr "ground_planeShape.iog" "clamp_matSG.dsm" -na;
connectAttr "clamp_matSG.msg" "materialInfo1.sg";
connectAttr "polyCube1.out" "transformGeometry1.ig";
connectAttr "clamp_matSG.pa" ":renderPartition.st" -na;
connectAttr "clamp_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "rubber_bar_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_rubber_stretch_graphShape.iog" ":initialShadingGroup.dsm" -na;
// End of 09_extreme_rubber_stretch.ma
