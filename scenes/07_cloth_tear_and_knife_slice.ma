//Maya ASCII 2027 scene
//Name: 07_cloth_tear_and_knife_slice.ma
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
fileInfo "UUID" "4BD80ADE-4C51-081B-58FC-9CBAC2B03FBB";
createNode transform -s -n "persp";
	rename -uid "91118D5C-43C8-7E6A-BCC3-1AB7A15F109B";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 45 75 210 ;
	setAttr ".r" -type "double3" -5.3202705531560905 12.09475707701209 1.5237138527662871e-13 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "D48BFAE7-4211-471E-5565-4C818385170E";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "66E12154-47A1-94A4-4ABD-EBB204B8746C";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "55895EFC-4589-ED21-D5AB-4CB7EB157742";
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
	rename -uid "A535A2AD-49C8-BA7E-2927-4C87986463A5";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "303001AB-43D1-769F-2902-88ADF1D0791E";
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
	rename -uid "16454481-42AF-2806-D32D-A3918EA8CD22";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "EBB4FA1C-49C5-B710-F24E-4282A297121F";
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
	rename -uid "EC6F6584-4FE0-C6B6-114E-77ACEC6D4853";
createNode transform -n "panel_left_in" -p "inputs_grp";
	rename -uid "8C17FCE3-4A3E-8706-E07F-73AD3E802D0E";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" -27.5 55 0 ;
	setAttr ".sp" -type "double3" -27.5 55 0 ;
createNode mesh -n "panel_left_inShape" -p "panel_left_in";
	rename -uid "DC539D8A-4879-B24B-9579-18B80ADA74DD";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".gtag[0].gtagnm" -type "string" "outer_edge";
	setAttr ".gtag[0].gtagcmp" -type "componentList" 21 "vtx[0]" "vtx[15]" "vtx[30]" "vtx[45]" "vtx[60]" "vtx[75]" "vtx[90]" "vtx[105]" "vtx[120]" "vtx[135]" "vtx[150]" "vtx[165]" "vtx[180]" "vtx[195]" "vtx[210]" "vtx[225]" "vtx[240]" "vtx[255]" "vtx[270]" "vtx[285]" "vtx[300]";
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "panel_right_in" -p "inputs_grp";
	rename -uid "7A542D0A-4E25-913C-60AD-4CBE043A8C76";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 27.5 55 0 ;
	setAttr ".sp" -type "double3" 27.5 55 0 ;
createNode mesh -n "panel_right_inShape" -p "panel_right_in";
	rename -uid "667CA464-433B-11D2-15EA-359E98ECAC3A";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".gtag[0].gtagnm" -type "string" "outer_edge";
	setAttr ".gtag[0].gtagcmp" -type "componentList" 21 "vtx[14]" "vtx[29]" "vtx[44]" "vtx[59]" "vtx[74]" "vtx[89]" "vtx[104]" "vtx[119]" "vtx[134]" "vtx[149]" "vtx[164]" "vtx[179]" "vtx[194]" "vtx[209]" "vtx[224]" "vtx[239]" "vtx[254]" "vtx[269]" "vtx[284]" "vtx[299]" "vtx[314]";
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "colliders_grp";
	rename -uid "D9C7B6F0-4EE1-2FEC-8D5C-149C0911D987";
createNode transform -n "left_post" -p "colliders_grp";
	rename -uid "E97F80D4-4E75-C7C8-90FA-FABCE4F53C6D";
	setAttr ".t" -type "double3" -56 55 0 ;
createNode mesh -n "left_postShape" -p "left_post";
	rename -uid "46B8411D-4CF8-DC44-C251-2BA9B0486E60";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "right_post" -p "colliders_grp";
	rename -uid "1203152E-47A7-45C2-259E-D0A7AAD4589A";
	setAttr ".t" -type "double3" 56 55 0 ;
createNode mesh -n "right_postShape" -p "right_post";
	rename -uid "0308EF0D-400F-6322-9EC4-4790249EE6FF";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "knife_blade" -p "colliders_grp";
	rename -uid "2637230D-49CD-9FE2-5396-2985D7FB984B";
createNode mesh -n "knife_bladeShape" -p "knife_blade";
	rename -uid "E44BBE7B-4257-D047-7267-10B6E5BCBF1F";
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
	rename -uid "C9376CA3-4D18-9628-999C-5C93F883A7F5";
createNode mesh -n "ground_planeShape" -p "ground_plane";
	rename -uid "AF1EC1A2-4CE3-4BA6-234E-C4943CAA7460";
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
	rename -uid "BE6A3E10-403D-1863-6531-608416B25FFD";
createNode transform -n "nedo_knife_slice_graph" -p "sim_grp";
	rename -uid "D3CF94F6-4FBA-51DB-F579-30A8A617524D";
createNode bifrostGraphShape -n "nedo_knife_slice_graphShape" -p "nedo_knife_slice_graph";
	rename -uid "C6C3E05A-43DE-F552-D896-079143237A8C";
	addAttr -r false -ci true -k true -sn "left_geo" -ln "left_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "right_geo" -ln "right_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "l_post_geo" -ln "l_post_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "r_post_geo" -ln "r_post_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "knife_geo" -ln "knife_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "ground_geo" -ln "ground_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -w false -ci true -sn "out_left" -ln "out_left" -dt "bifData";
	addAttr -w false -ci true -sn "out_right" -ln "out_right" -dt "bifData";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"left_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"right_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"l_post_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"r_post_geo\"\n                                                },\n                         "
		+ "                       {\n                                                    \"metaName\": \"knife_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"ground_geo\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"0 817\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n     "
		+ "                       \"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_left\"\n                                                },\n                                                {\n                                                    \"metaName\": \"out_right\"\n                                                }\n                                            ]\n                                        },\n                 "
		+ "                       {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 817\"\n                                        }\n                                    ]\n                                },\n                                {\n                                    \"metaName\": \"output1\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\"\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                       "
		+ "     \"metaValue\": \"5170 817\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"07 - KNIFE-SLICED BREAKABLE STITCH SEAM (`break_distance`)\"\n                        },\n                        {\n                         "
		+ "   \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Two stitched Cotton panels held under tension while an animated knife collider slices cleanly down the center seam.\\n- `nedo_stitch_constraint.break_distance = 0.35 cm` snaps individual stitches permanently inside CUDA Graph.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n  "
		+ "                  \"metaName\": \"backdrop1\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1. FRAME-1 PREP & CACHING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Outer edge attachment tags (`point_*_tag`) are cached on frame 1 via `compute_on_frame`.\"\n                        },\n                        {\n                            \""
		+ "metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#283898a8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 1300 645\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop2\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n  "
		+ "                          \"metaValue\": \"2. SOURCES & COLLIDERS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1890 60 420 1035\"\n                        }\n                    ]\n                },\n                {\n                "
		+ "    \"metaName\": \"backdrop3\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n   "
		+ "                         \"metaType\": \"string\",\n                            \"metaValue\": \"#28da9652\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2490 60 420 1685\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop4\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            "
		+ "\"metaValue\": \"4. NEDO GPU SOLVER\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Warp CUDA Graph solver.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2835b073\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3090 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"meta"
		+ "data\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n"
		+ "                            \"metaValue\": \"#28b0589c\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3690 60 1300 1635\"\n                        }\n                    ]\n                }\n            ],\n            \"ports\": [\n                {\n                    \"portName\": \"left_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"right_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"l_post_geo\",\n                    \"portDirection\": \"input\",\n        "
		+ "            \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"r_post_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"knife_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"ground_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_left\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_right\",\n                    \"portD"
		+ "irection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],\n            \"compoundNodes\": [\n                {\n                    \"nodeName\": \"make_nedo_cloth\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_cloth\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\",\n                            \"m1\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"portMetada"
		+ "ta:geometry.m1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_collider\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"c0\",\n                            \"c1\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n  "
		+ "                          \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 695\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_attach_constraint\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_attach_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_attach_constraint1\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_attach_constraint\",\n                    \"metadata"
		+ "\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 605\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_stitch_constraint\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_stitch_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 1010\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\","
		+ "\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 1345\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n                    \"nodeType\": \"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\"\n                        ],\n                        \"colliders\": [\n                            \"k0\"\n                        ],\n                        \"influences\": [],\n                        \"constraints\": [\n                            \"c0\",\n                            \"c1\",\n                            \"c2"
		+ "\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.k0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c0:quick_create\",\n                            \"metaType\": \"string\",\n                 "
		+ "           \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:constraints.c2:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo"
		+ "_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3140 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"ge"
		+ "t_from_array1\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_component_tag\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"t"
		+ "o_int\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_c"
		+ "omponent_tag1\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_int1\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 425\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on"
		+ "_frame1\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeNam"
		+ "e\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 200\"\n                        }\n                    ]\n                },\n                {\n     "
		+ "               \"nodeName\": \"update_mesh_normals1\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 950\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat1\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 1205\"\n                        }\n                    ]\n               "
		+ " },\n                {\n                    \"nodeName\": \"assign_material1\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 535\"\n                        }\n                    ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".left_geo\",\n                    \"target\": \"get_component_tag.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag.tag_indices\",\n                    \"target\": \"to_int.from\"\n                },\n                {\n                    \"source\": \"to_int.int\",\n               "
		+ "     \"target\": \"compute_on_frame.value_to_pull\"\n                },\n                {\n                    \"source\": \".right_geo\",\n                    \"target\": \"get_component_tag1.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag1.tag_indices\",\n                    \"target\": \"to_int1.from\"\n                },\n                {\n                    \"source\": \"to_int1.int\",\n                    \"target\": \"compute_on_frame1.value_to_pull\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"nedo_attach_constraint.vertex_indices\"\n                },\n                {\n                    \"source\": \".l_post_geo\",\n                    \"target\": \"nedo_attach_constraint.target_geometry\"\n                },\n           "
		+ "     {\n                    \"source\": \"compute_on_frame1.cached_value\",\n                    \"target\": \"nedo_attach_constraint1.vertex_indices\"\n                },\n                {\n                    \"source\": \".r_post_geo\",\n                    \"target\": \"nedo_attach_constraint1.target_geometry\"\n                },\n                {\n                    \"source\": \".left_geo\",\n                    \"target\": \"make_nedo_cloth.geometry.m0\"\n                },\n                {\n                    \"source\": \".right_geo\",\n                    \"target\": \"make_nedo_cloth.geometry.m1\"\n                },\n                {\n                    \"source\": \".knife_geo\",\n                    \"target\": \"make_nedo_collider.geometry.c0\"\n                },\n                {\n                    \"source\": \".ground_geo\",\n                    \"target\":"
		+ " \"make_nedo_collider.geometry.c1\"\n                },\n                {\n                    \"source\": \"make_nedo_cloth.cloth_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"make_nedo_collider.collider\",\n                    \"target\": \"simulate_nedo.colliders.k0\"\n                },\n                {\n                    \"source\": \"nedo_attach_constraint.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c0\"\n                },\n                {\n                    \"source\": \"nedo_attach_constraint1.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c1\"\n                },\n                {\n                    \"source\": \"nedo_stitch_constraint.constraint\",\n                    \"target\": \"simulate_nedo.constraints."
		+ "c2\"\n                },\n                {\n                    \"source\": \"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get_from_array.array\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get_from_array1.array\"\n                },\n                {\n                    \"source\": \"get_from_array.value\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\",\n                    \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": "
		+ "\"standard_surface_mat.standard_surface\",\n                    \"target\": \"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n                    \"target\": \".out_left\"\n                },\n                {\n                    \"source\": \"get_from_array1.value\",\n                    \"target\": \"update_mesh_normals1.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals1.out_mesh\",\n                    \"target\": \"assign_material1.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat1.standard_surface\",\n                    \"target\": \"assign_material1.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material1.out_geometry\",\n       "
		+ "             \"target\": \".out_right\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"make_nedo_cloth.stretch_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"12f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.area_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"22f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"5000f\"\n                },\n                {\n                    \"valueName\": \"nedo_attach_constraint1.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"5000f\"\n             "
		+ "   },\n                {\n                    \"valueName\": \"nedo_attach_constraint1.source_index\",\n                    \"valueType\": \"int\",\n                    \"value\": \"1L\"\n                },\n                {\n                    \"valueName\": \"nedo_stitch_constraint.vertex_indices\",\n                    \"valueType\": \"array<int>\",\n                    \"value\": [\n                        \"14L\",\n                        \"315L\",\n                        \"29L\",\n                        \"330L\",\n                        \"44L\",\n                        \"345L\",\n                        \"59L\",\n                        \"360L\",\n                        \"74L\",\n                        \"375L\",\n                        \"89L\",\n                        \"390L\",\n                        \"104L\",\n                        \"405L\",\n                        "
		+ "\"119L\",\n                        \"420L\",\n                        \"134L\",\n                        \"435L\",\n                        \"149L\",\n                        \"450L\",\n                        \"164L\",\n                        \"465L\",\n                        \"179L\",\n                        \"480L\",\n                        \"194L\",\n                        \"495L\",\n                        \"209L\",\n                        \"510L\",\n                        \"224L\",\n                        \"525L\",\n                        \"239L\",\n                        \"540L\",\n                        \"254L\",\n                        \"555L\",\n                        \"269L\",\n                        \"570L\",\n                        \"284L\",\n                        \"585L\",\n                        \"299L\",\n                        \"600L\",\n              "
		+ "          \"314L\",\n                        \"615L\"\n                    ]\n                },\n                {\n                    \"valueName\": \"nedo_stitch_constraint.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"150f\"\n                },\n                {\n                    \"valueName\": \"nedo_stitch_constraint.break_distance\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.349999994f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.iterations\",\n                    \"valueType\": \"int\",\n                    \"value\": \"15L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1.5f\"\n             "
		+ "   },\n                {\n                    \"valueName\": \"nedo_solver_settings.collision_thickness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.5f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.collision_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"5000f\"\n                },\n                {\n                    \"valueName\": \"get_from_array1.index\",\n                    \"valueType\": \"long\",\n                    \"value\": \"1\"\n                },\n                {\n                    \"valueName\": \"get_component_tag.tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_outer_edge_tag\"\n                },\n                {\n                    \"valueName\": \"get_component_tag1.tag\","
		+ "\n                    \"valueType\": \"string\",\n                    \"value\": \"point_outer_edge_tag\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.899999976f\",\n                        \"y\": \"0.349999994f\",\n                        \"z\": \"0.25f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n"
		+ "                    \"valueName\": \"standard_surface_mat.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.base_color\",\n               "
		+ "     \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.25f\",\n                        \"y\": \"0.649999976f\",\n                        \"z\": \"0.850000024f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n "
		+ "                   \"valueName\": \"standard_surface_mat1.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                }\n            ],\n            \"reservedNodeNames\": [\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    \"name\": \"output\"\n                },\n                {\n                    \"name\": \"output1\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.2.0.8\",\n                \"NeDO\": \"1.0.0\",\n                \"bif\": \"3.2.0.8\",\n                \"simulation\": \"3.2.0.8\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.2.0.8-202606111256-3f35fd9";
	setAttr -k on ".left_geo";
	setAttr -k on ".right_geo";
	setAttr -k on ".l_post_geo";
	setAttr -k on ".r_post_geo";
	setAttr -k on ".knife_geo";
	setAttr -k on ".ground_geo";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "977C643C-45A1-5B1C-7B08-549E9DFF6FCB";
	setAttr -s 4 ".lnk";
	setAttr -s 4 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderSettings";
	rename -uid "1434A08D-48C3-9F66-9FB0-928EDB5862B4";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".asp" -type "string" "UsdDefaultRenderSettings,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "4EFC7E77-4C90-9021-7A6C-F2A53430E20F";
createNode displayLayer -n "defaultLayer";
	rename -uid "5D89E908-46C7-A734-5783-E1A501350D35";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "2BF831AD-42E8-083A-AE26-94BD6DFCCA3C";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "7F5CECB9-40D9-51CA-3B85-7C8A0E3A25A2";
	setAttr ".g" yes;
createNode standardSurface -n "post_mat";
	rename -uid "265CD285-417A-9CCA-69DD-0297E6723D8E";
	setAttr ".bc" -type "float3" 0.28 0.30000001 0.34 ;
	setAttr ".sr" 0.5;
createNode shadingEngine -n "post_matSG";
	rename -uid "74F0E940-4FE3-9B5C-CE4F-50A40CD380BA";
	setAttr ".ihi" 0;
	setAttr -s 3 ".dsm";
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo1";
	rename -uid "9FC38B48-4BEC-786A-8DCB-CD93539065D1";
createNode standardSurface -n "blade_mat";
	rename -uid "1D28572C-44E8-F590-A51A-49B3B3BEAD7E";
	setAttr ".bc" -type "float3" 0.85000002 0.87 0.89999998 ;
	setAttr ".sr" 0.15000000596046448;
createNode shadingEngine -n "blade_matSG";
	rename -uid "D98F7058-41E6-BF96-77D5-D7B8C3DF653C";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo2";
	rename -uid "B065C435-4AD9-0FE8-2720-9EB921D8A234";
createNode polyPlane -n "polyPlane1";
	rename -uid "450AE0FB-4069-99D8-7286-36BB39400847";
	setAttr ".ax" -type "double3" 0 0 1 ;
	setAttr ".w" 55;
	setAttr ".h" 80;
	setAttr ".sw" 14;
	setAttr ".sh" 20;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "48240DD6-4EB3-A434-B394-E9AF19923604";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 -27.5 55 0 1;
createNode polyPlane -n "polyPlane2";
	rename -uid "1DA02213-4581-8C2E-C80D-AD83752C65B1";
	setAttr ".ax" -type "double3" 0 0 1 ;
	setAttr ".w" 55;
	setAttr ".h" 80;
	setAttr ".sw" 14;
	setAttr ".sh" 20;
createNode transformGeometry -n "transformGeometry2";
	rename -uid "FAD9B7F2-4952-52EB-FB27-F1B466133709";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 27.5 55 0 1;
createNode polyCube -n "polyCube1";
	rename -uid "33D67F1A-460D-EB34-8611-4DB0676F2222";
	setAttr ".w" 4;
	setAttr ".h" 86;
	setAttr ".d" 6;
createNode animCurveTL -n "left_post_translateX";
	rename -uid "7766EA9F-4493-6BF1-E8A4-0EAC5EA27D88";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 2 ".ktv[0:1]"  1 -56 20 -59;
createNode polyCube -n "polyCube2";
	rename -uid "B9BA668A-45A6-E74F-3AA1-25904CC6B0D8";
	setAttr ".w" 4;
	setAttr ".h" 86;
	setAttr ".d" 6;
createNode animCurveTL -n "right_post_translateX";
	rename -uid "619ACF5D-4850-6F87-015B-EB8324892072";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 2 ".ktv[0:1]"  1 56 20 59;
createNode polyCube -n "polyCube3";
	rename -uid "67825244-4B06-7755-2F82-A5BD975FDAFC";
	setAttr ".w" 4;
	setAttr ".h" 14;
	setAttr ".d" 48;
createNode animCurveTL -n "knife_blade_translateY";
	rename -uid "77D46AE8-4BBB-6936-17BE-6E993BC4E695";
	setAttr ".tan" 18;
	setAttr ".wgt" no;
	setAttr -s 3 ".ktv[0:2]"  1 108 12 98 55 6;
createNode polyPlane -n "polyPlane3";
	rename -uid "1DF9B797-4A58-1AE2-C0B2-2F85622B816A";
	setAttr ".w" 300;
	setAttr ".h" 300;
	setAttr ".sw" 4;
	setAttr ".sh" 4;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "902824EF-419E-C630-A310-BE813218A778";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "445EC8CF-4D18-4688-AF19-6B8CA0710D41";
	setAttr ".b" -type "string" "playbackOptions -min 1 -max 90 -ast 1 -aet 90 ";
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
connectAttr "transformGeometry1.og" "panel_left_inShape.i";
connectAttr "transformGeometry2.og" "panel_right_inShape.i";
connectAttr "left_post_translateX.o" "left_post.tx";
connectAttr "polyCube1.out" "left_postShape.i";
connectAttr "right_post_translateX.o" "right_post.tx";
connectAttr "polyCube2.out" "right_postShape.i";
connectAttr "knife_blade_translateY.o" "knife_blade.ty";
connectAttr "polyCube3.out" "knife_bladeShape.i";
connectAttr "polyPlane3.out" "ground_planeShape.i";
connectAttr ":time1.o" "nedo_knife_slice_graphShape.Simulation__time";
connectAttr "panel_left_inShape.w" "nedo_knife_slice_graphShape.left_geo";
connectAttr "panel_right_inShape.w" "nedo_knife_slice_graphShape.right_geo";
connectAttr "left_postShape.w" "nedo_knife_slice_graphShape.l_post_geo";
connectAttr "right_postShape.w" "nedo_knife_slice_graphShape.r_post_geo";
connectAttr "knife_bladeShape.w" "nedo_knife_slice_graphShape.knife_geo";
connectAttr "ground_planeShape.w" "nedo_knife_slice_graphShape.ground_geo";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "post_matSG.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "blade_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "post_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "blade_matSG.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "post_mat.oc" "post_matSG.ss";
connectAttr "left_postShape.iog" "post_matSG.dsm" -na;
connectAttr "right_postShape.iog" "post_matSG.dsm" -na;
connectAttr "ground_planeShape.iog" "post_matSG.dsm" -na;
connectAttr "post_matSG.msg" "materialInfo1.sg";
connectAttr "blade_mat.oc" "blade_matSG.ss";
connectAttr "knife_bladeShape.iog" "blade_matSG.dsm" -na;
connectAttr "blade_matSG.msg" "materialInfo2.sg";
connectAttr "polyPlane1.out" "transformGeometry1.ig";
connectAttr "polyPlane2.out" "transformGeometry2.ig";
connectAttr "post_matSG.pa" ":renderPartition.st" -na;
connectAttr "blade_matSG.pa" ":renderPartition.st" -na;
connectAttr "post_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "blade_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "panel_left_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "panel_right_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_knife_slice_graphShape.iog" ":initialShadingGroup.dsm" -na;
// End of 07_cloth_tear_and_knife_slice.ma
