//Maya ASCII 2027 scene
//Name: 08_softbody_tet_presets.ma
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
fileInfo "UUID" "A1E162E1-4AF3-E6BF-4653-6DA3A0A78FA8";
createNode transform -s -n "persp";
	rename -uid "C5FE9673-4031-EDC4-4813-35906E79AF43";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 95 290 ;
	setAttr ".r" -type "double3" -10.356996739115669 0 0 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "4AF735B3-410D-4929-21FE-45A3324B0DCE";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "34DD7DFA-4D2C-9317-3B30-298914026C80";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "502B14CE-4759-C690-0607-168E89AB572A";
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
	rename -uid "35BFBDDF-4645-47FE-31C3-83BFBD536B3F";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "A8248130-4DDF-B911-BBFD-0FA5FCB25102";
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
	rename -uid "7C373FD2-4307-02B3-E3DD-98BAEA572EDA";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "67262844-48CD-7FD4-C47F-AF8059C81279";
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
	rename -uid "C68A6111-4E0B-8472-50A2-FBAC70CD4B78";
createNode transform -n "torus_jelly_in" -p "inputs_grp";
	rename -uid "45A48D25-4F58-AE83-8823-6DBFF2609323";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" -64 78 0 ;
	setAttr ".sp" -type "double3" -64 78 0 ;
createNode mesh -n "torus_jelly_inShape" -p "torus_jelly_in";
	rename -uid "EDD987CF-4568-FD18-11CD-6483BA838AA1";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "torus_soft_rubber_in" -p "inputs_grp";
	rename -uid "24F01022-4DDD-D86E-975D-6991D4E1424D";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 0 78 0 ;
	setAttr ".sp" -type "double3" 0 78 0 ;
createNode mesh -n "torus_soft_rubber_inShape" -p "torus_soft_rubber_in";
	rename -uid "1FA5808B-4539-D7B2-31F7-00ABEE32E096";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "torus_rigid_in" -p "inputs_grp";
	rename -uid "1C13DD6F-4537-A7BC-7999-78B41EEA09E4";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 64 78 0 ;
	setAttr ".sp" -type "double3" 64 78 0 ;
createNode mesh -n "torus_rigid_inShape" -p "torus_rigid_in";
	rename -uid "A1C7F3FC-4ADC-DBA0-0F06-84934B03AAD9";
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
	rename -uid "D336291C-4730-A3B3-20D2-2D850A86183C";
createNode transform -n "ground_plane" -p "colliders_grp";
	rename -uid "7E10F6F6-4FA1-0782-A4E8-B58E8FF8A803";
createNode mesh -n "ground_planeShape" -p "ground_plane";
	rename -uid "54309723-4CA2-EBDB-EF0D-25A11B5CB654";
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
	rename -uid "E244FEC9-48AB-A9C3-98F0-CA9D6C922F21";
createNode transform -n "nedo_softbody_presets_graph" -p "sim_grp";
	rename -uid "10DBDCD2-4814-FA88-F007-BEA643A47D1B";
createNode bifrostGraphShape -n "nedo_softbody_presets_graphShape" -p "nedo_softbody_presets_graph";
	rename -uid "150D9513-4416-77CF-8A49-CBB2A621301A";
	addAttr -r false -ci true -k true -sn "t1_geo" -ln "t1_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "t2_geo" -ln "t2_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "t3_geo" -ln "t3_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "ground_geo" -ln "ground_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -w false -ci true -sn "out_jelly" -ln "out_jelly" -dt "bifData";
	addAttr -w false -ci true -sn "out_soft_rubber" -ln "out_soft_rubber" -dt "bifData";
	addAttr -w false -ci true -sn "out_firm_rubber" -ln "out_firm_rubber" -dt "bifData";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"t1_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"t2_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"t3_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"ground_geo\"\n                                                }\n                                   "
		+ "         ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"0 1111\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n                            \"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n            "
		+ "                                \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_jelly\"\n                                                },\n                                                {\n                                                    \"metaName\": \"out_soft_rubber\"\n                                                },\n                                                {\n                                                    \"metaName\": \"out_firm_rubber\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n         "
		+ "                                   \"metaValue\": \"4730 1111\"\n                                        }\n                                    ]\n                                },\n                                {\n                                    \"metaName\": \"output1\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\"\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"4730 1111\"\n                                        }\n                                    ]\n                                }\n                           "
		+ " ]\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"08 - VOLUMETRIC SOFT-BODY STIFFNESS COMPARISON (`tetrahedralize_mesh` + `make_nedo_tet`)\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Three tori converted"
		+ " to volumetric tetrahedra in-graph (`fTetWild`) dropping side-by-side with extreme stiffness contrast:\\n- Left = Ultra-Squishy Jelly (`stiffness = 600`), Center = Bouncy Rubber (`8,000`), Right = Rock-Hard Rigid (`350,000`).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop1\",\n                    \"metadata\": [\n                        {\n                 "
		+ "           \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1. FRAME-1 PREP & CACHING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"`tetrahedralize_mesh` is wrapped in `compute_on_frame` so fTetWild runs ONCE on frame 1 (0.0 ms/f after!).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"me"
		+ "taValue\": \"#283898a8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 860 1140\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop2\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2. SOURCES & COLLIDERS\"\n                        },\n              "
		+ "          {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1450 60 420 2025\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop3\",\n                    \"metadata\": [\n                        {\n             "
		+ "               \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28da9652\"\n "
		+ "                       },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2050 60 420 540\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop4\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4. NEDO GPU SOLVER\"\n                        },\n                        {\n                  "
		+ "          \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Warp CUDA Graph solver.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2835b073\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2650 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                     "
		+ "       \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28b0589c\"\n                        },\n                        {"
		+ "\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3250 60 1300 2385\"\n                        }\n                    ]\n                }\n            ],\n            \"ports\": [\n                {\n                    \"portName\": \"t1_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"t2_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"t3_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"ground_"
		+ "geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_jelly\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_soft_rubber\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_firm_rubber\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],\n            \"compoundNodes\": [\n                {\n                    \"nodeName\": \"make_nedo_tet\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n        "
		+ "            \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1500 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet1\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n  "
		+ "                  \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1500 695\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet2\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet"
		+ "\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1500 1190\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_collider\",\n                    \"nodeType\": \"Simulation::NeDO::ma"
		+ "ke_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"c0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1500 1685\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2100 200\"\n          "
		+ "              }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n                    \"nodeType\": \"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\",\n                            \"s1\",\n                            \"s2\"\n                        ],\n                        \"colliders\": [\n                            \"k0\"\n                        ],\n                        \"influences\": [],\n                        \"constraints\": []\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simul"
		+ "ation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:sources.s1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:sources.s2:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.k0:quick_create\",\n                            \"metaType\": \"string\",\n                     "
		+ "       \"metaValue\": \"Simulation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2700 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3300 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_ar"
		+ "ray1\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3300 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array2\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3300 710\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"tetrahedralize_me"
		+ "sh\",\n                    \"nodeType\": \"Simulation::NeDO::tetrahedralize_mesh\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"t"
		+ "etrahedralize_mesh1\",\n                    \"nodeType\": \"Simulation::NeDO::tetrahedralize_mesh\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 535\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame1\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 455\"\n                        }\n                    ]\n                },\n                {\n                   "
		+ " \"nodeName\": \"tetrahedralize_mesh2\",\n                    \"nodeType\": \"Simulation::NeDO::tetrahedralize_mesh\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 870\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame2\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 710\"\n                        }\n                    ]\n                },\n                {\n "
		+ "                   \"nodeName\": \"update_mesh_normals\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 455\"\n                        }\n                    ]\n              "
		+ "  },\n                {\n                    \"nodeName\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals1\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 950\"\n                        }\n                    "
		+ "]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat1\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 1205\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material1\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 535\"\n                    "
		+ "    }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals2\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 1700\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat2\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"374"
		+ "0 1955\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material2\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 870\"\n                        }\n                    ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".t1_geo\",\n                    \"target\": \"tetrahedralize_mesh.mesh\"\n                },\n                {\n                    \"source\": \"tetrahedralize_mesh.out_mesh\",\n                    \"target\": \"compute_on_frame.value_to_pull\"\n              "
		+ "  },\n                {\n                    \"source\": \".t2_geo\",\n                    \"target\": \"tetrahedralize_mesh1.mesh\"\n                },\n                {\n                    \"source\": \"tetrahedralize_mesh1.out_mesh\",\n                    \"target\": \"compute_on_frame1.value_to_pull\"\n                },\n                {\n                    \"source\": \".t3_geo\",\n                    \"target\": \"tetrahedralize_mesh2.mesh\"\n                },\n                {\n                    \"source\": \"tetrahedralize_mesh2.out_mesh\",\n                    \"target\": \"compute_on_frame2.value_to_pull\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"make_nedo_tet.geometry.m0\"\n                },\n                {\n                    \"source\": \"compute_on_frame1.cache"
		+ "d_value\",\n                    \"target\": \"make_nedo_tet1.geometry.m0\"\n                },\n                {\n                    \"source\": \"compute_on_frame2.cached_value\",\n                    \"target\": \"make_nedo_tet2.geometry.m0\"\n                },\n                {\n                    \"source\": \".ground_geo\",\n                    \"target\": \"make_nedo_collider.geometry.c0\"\n                },\n                {\n                    \"source\": \"make_nedo_tet.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"make_nedo_tet1.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s1\"\n                },\n                {\n                    \"source\": \"make_nedo_tet2.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s2\"\n "
		+ "               },\n                {\n                    \"source\": \"make_nedo_collider.collider\",\n                    \"target\": \"simulate_nedo.colliders.k0\"\n                },\n                {\n                    \"source\": \"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.tet_mesh\",\n                    \"target\": \"get_from_array.array\"\n                },\n                {\n                    \"source\": \"simulate_nedo.tet_mesh\",\n                    \"target\": \"get_from_array1.array\"\n                },\n                {\n                    \"source\": \"simulate_nedo.tet_mesh\",\n                    \"target\": \"get_from_array2.array\"\n                },\n                {\n                    \"source\": \"get_from_"
		+ "array.value\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\",\n                    \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat.standard_surface\",\n                    \"target\": \"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n                    \"target\": \".out_jelly\"\n                },\n                {\n                    \"source\": \"get_from_array1.value\",\n                    \"target\": \"update_mesh_normals1.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals1.out_mesh\",\n                    \"target\": \"assign_mater"
		+ "ial1.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat1.standard_surface\",\n                    \"target\": \"assign_material1.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material1.out_geometry\",\n                    \"target\": \".out_soft_rubber\"\n                },\n                {\n                    \"source\": \"get_from_array2.value\",\n                    \"target\": \"update_mesh_normals2.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals2.out_mesh\",\n                    \"target\": \"assign_material2.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat2.standard_surface\",\n                    \"target\": \"assign_material2.surface_material\"\n                "
		+ "},\n                {\n                    \"source\": \"assign_material2.out_geometry\",\n                    \"target\": \".out_firm_rubber\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"make_nedo_tet.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"900f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"600f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.volume_preservation\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.300000012f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.friction\",\n             "
		+ "       \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1100f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"8000f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.volume_preservation\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.419999987f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.5f\"\n                },\n   "
		+ "             {\n                    \"valueName\": \"make_nedo_tet2.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1800f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"350000f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.volume_preservation\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.substeps\",\n         "
		+ "           \"valueType\": \"int\",\n                    \"value\": \"12L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.iterations\",\n                    \"valueType\": \"int\",\n                    \"value\": \"14L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.25f\"\n                },\n                {\n                    \"valueName\": \"get_from_array1.index\",\n                    \"valueType\": \"long\",\n                    \"value\": \"1\"\n                },\n                {\n                    \"valueName\": \"get_from_array2.index\",\n                    \"valueType\": \"long\",\n                    \"value\": \"2\"\n                },\n                {\n                  "
		+ "  \"valueName\": \"tetrahedralize_mesh.tet_size_ratio\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0900000036f\"\n                },\n                {\n                    \"valueName\": \"tetrahedralize_mesh1.tet_size_ratio\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0900000036f\"\n                },\n                {\n                    \"valueName\": \"tetrahedralize_mesh2.tet_size_ratio\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0900000036f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base_color\",\n               "
		+ "     \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.949999988f\",\n                        \"y\": \"0.300000012f\",\n                        \"z\": \"0.550000012f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.150000006f\"\n                },\n                "
		+ "{\n                    \"valueName\": \"standard_surface_mat.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.200000003f\",\n                        \"y\": \"0.779999971f\",\n                        \"z\": \"0.449999988f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.metalness\",\n                    \"valueType\": \"float\",\n               "
		+ "     \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.349999994f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat1.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"v"
		+ "alueName\": \"standard_surface_mat2.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.25f\",\n                        \"y\": \"0.479999989f\",\n                        \"z\": \"0.899999976f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"v"
		+ "alue\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat2.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.surface_only_output\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"true\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.surface_only_output\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"true\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.surface_only_output\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"true\"\n                }\n            ],\n            \"reservedNodeNames\": ["
		+ "\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    \"name\": \"output\"\n                },\n                {\n                    \"name\": \"output1\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.2.0.8\",\n                \"NeDO\": \"1.0.0\",\n                \"bif\": \"3.2.0.8\",\n                \"simulation\": \"3.2.0.8\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.2.0.8-202606111256-3f35fd9";
	setAttr -k on ".t1_geo";
	setAttr -k on ".t2_geo";
	setAttr -k on ".t3_geo";
	setAttr -k on ".ground_geo";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "2C68E5AB-4704-1DAD-E0D9-A0A6AB7CA877";
	setAttr -s 3 ".lnk";
	setAttr -s 3 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderSettings";
	rename -uid "DC90309C-4ADD-05E1-E44F-F6ACD5EDD1E9";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".asp" -type "string" "UsdDefaultRenderSettings,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "367A7C0F-4E34-428D-0F5C-D9857DDB427A";
createNode displayLayer -n "defaultLayer";
	rename -uid "FEC5FC94-4AD0-A5EB-C1F6-C9896B00C492";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "3843D730-4790-ED1A-2989-BAB8A99A0812";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "C31C9049-44AA-5F20-0424-C1B546A952CD";
	setAttr ".g" yes;
createNode standardSurface -n "ramp_mat";
	rename -uid "A806E234-4E37-E761-C931-22AA42550A9B";
	setAttr ".bc" -type "float3" 0.28 0.30000001 0.34 ;
	setAttr ".sr" 0.5;
createNode shadingEngine -n "ramp_matSG";
	rename -uid "EB0A38CB-46B1-CE17-518E-53B5DCBD2BF8";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo1";
	rename -uid "1B13CBDB-4842-C8A9-B7AC-C1920CC8955C";
createNode polyTorus -n "polyTorus1";
	rename -uid "11D23C88-498A-5B0F-68E8-2390243E96E9";
	setAttr ".r" 18;
	setAttr ".sr" 7;
	setAttr ".sh" 14;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "878EE63D-4C3A-D200-FF75-EA9752FB107F";
	setAttr ".txf" -type "matrix" 0.92718385456678742 0.37460659341591201 0 0 -0.37460659341591201 0.92718385456678742 0 0
		 0 0 1 0 -64 78 0 1;
createNode polyTorus -n "polyTorus2";
	rename -uid "209A9412-4684-7B91-92A3-D3918806F17F";
	setAttr ".r" 18;
	setAttr ".sr" 7;
	setAttr ".sh" 14;
createNode transformGeometry -n "transformGeometry2";
	rename -uid "D5A312DC-4CD6-370C-D679-2E8F36659D9A";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 0.86602540378443871 0.49999999999999994 0
		 0 -0.49999999999999994 0.86602540378443871 0 0 78 0 1;
createNode polyTorus -n "polyTorus3";
	rename -uid "2F82AF73-46AA-655B-C135-1A86D41B8EC1";
	setAttr ".r" 18;
	setAttr ".sr" 7;
	setAttr ".sh" 14;
createNode transformGeometry -n "transformGeometry3";
	rename -uid "38809044-4C7F-D143-0A63-7D87286F5F11";
	setAttr ".txf" -type "matrix" 0.92718385456678742 -0.37460659341591201 0 0 0.37460659341591201 0.92718385456678742 0 0
		 0 0 1 0 64 78 0 1;
createNode polyPlane -n "polyPlane1";
	rename -uid "78CFEA58-431F-A448-BF75-AFA7375B6117";
	setAttr ".w" 350;
	setAttr ".h" 350;
	setAttr ".sw" 4;
	setAttr ".sh" 4;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "1C7E47BC-4215-6BC6-C335-998217B1F351";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "0C4D09C3-484A-2D83-651B-F989D980E0AA";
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
connectAttr "transformGeometry1.og" "torus_jelly_inShape.i";
connectAttr "transformGeometry2.og" "torus_soft_rubber_inShape.i";
connectAttr "transformGeometry3.og" "torus_rigid_inShape.i";
connectAttr "polyPlane1.out" "ground_planeShape.i";
connectAttr ":time1.o" "nedo_softbody_presets_graphShape.Simulation__time";
connectAttr "torus_jelly_inShape.w" "nedo_softbody_presets_graphShape.t1_geo";
connectAttr "torus_soft_rubber_inShape.w" "nedo_softbody_presets_graphShape.t2_geo"
		;
connectAttr "torus_rigid_inShape.w" "nedo_softbody_presets_graphShape.t3_geo";
connectAttr "ground_planeShape.w" "nedo_softbody_presets_graphShape.ground_geo";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "ramp_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "ramp_matSG.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "ramp_mat.oc" "ramp_matSG.ss";
connectAttr "ground_planeShape.iog" "ramp_matSG.dsm" -na;
connectAttr "ramp_matSG.msg" "materialInfo1.sg";
connectAttr "polyTorus1.out" "transformGeometry1.ig";
connectAttr "polyTorus2.out" "transformGeometry2.ig";
connectAttr "polyTorus3.out" "transformGeometry3.ig";
connectAttr "ramp_matSG.pa" ":renderPartition.st" -na;
connectAttr "ramp_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "torus_jelly_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "torus_soft_rubber_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "torus_rigid_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_softbody_presets_graphShape.iog" ":initialShadingGroup.dsm" -na
		;
// End of 08_softbody_tet_presets.ma
