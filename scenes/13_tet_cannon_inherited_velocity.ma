//Maya ASCII 2027 scene
//Name: 13_tet_cannon_inherited_velocity.ma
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
fileInfo "UUID" "0B024141-4278-4E38-D3CB-68AC1A5ECDB4";
createNode transform -s -n "persp";
	rename -uid "A351ED5A-457A-542B-C0E0-4D96676096B6";
	setAttr ".v" no;
	setAttr ".t" -type "double3" -15 125 340 ;
	setAttr ".r" -type "double3" -11.622636574671599 -2.5261169116196776 -6.0220700018872239e-13 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "395983A7-4867-0DD0-B89F-40A2BC82341D";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "AC1E5ECE-4B35-CD89-24B0-C583C9B0F2F8";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "ECE97732-4EBB-C0AA-5F8B-FD977A9BE516";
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
	rename -uid "18643CCC-442F-A9C4-C8D5-6CACBE4D6891";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "73D01D45-4180-CA85-81D2-7E86089F4053";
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
	rename -uid "72B0CFD7-4523-219D-5E32-DAB0932C39C3";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "637BC252-460D-6B85-33C6-54A9F4BF6DA5";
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
	rename -uid "41C18E0E-47AF-B888-2098-2B98697DB4BD";
createNode transform -n "torus_proto_in" -p "inputs_grp";
	rename -uid "8B3FA20D-40E2-9261-3589-F9999D2CE610";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" -110 62 0 ;
	setAttr ".sp" -type "double3" -110 62 0 ;
createNode mesh -n "torus_proto_inShape" -p "torus_proto_in";
	rename -uid "2FE63286-4A9C-B254-F676-F48807DCF690";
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
	rename -uid "5C81CF3C-4457-AC3C-EB90-47888D67DB24";
createNode transform -n "launcher_barrel_viz" -p "colliders_grp";
	rename -uid "E50FC082-4DD6-AB9E-C9E2-72AC7F6527DC";
	setAttr ".t" -type "double3" -142 54 0 ;
createNode mesh -n "launcher_barrel_vizShape" -p "launcher_barrel_viz";
	rename -uid "2EFC54EA-4A6A-4B88-0E0F-C9A7F61FD655";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "impact_wall" -p "colliders_grp";
	rename -uid "39798709-482A-DB32-E724-49B2A73C21BB";
	setAttr ".t" -type "double3" 85 70 0 ;
createNode mesh -n "impact_wallShape" -p "impact_wall";
	rename -uid "E5E8234B-4BE2-ACD0-6414-FEAFDB9DA7EE";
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
	rename -uid "C69999FC-4922-3E58-0CF6-69B13EC38548";
createNode mesh -n "ground_planeShape" -p "ground_plane";
	rename -uid "1E9F2B1C-42C9-087E-B7FA-D88950ECED6A";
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
	rename -uid "F4CB9ACD-42EB-2A2A-D9C4-6EBD08212CE0";
createNode transform -n "nedo_tet_cannon_graph" -p "sim_grp";
	rename -uid "1A525D01-449C-8621-7D91-0FB425351E08";
createNode bifrostGraphShape -n "nedo_tet_cannon_graphShape" -p "nedo_tet_cannon_graph";
	rename -uid "C46D73EA-460F-B235-9F2A-4DA232687258";
	addAttr -r false -ci true -k true -sn "torus_geo" -ln "torus_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "wall_geo" -ln "wall_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -r false -ci true -k true -sn "ground_geo" -ln "ground_geo" -dt "bifData" 
		-dt "vectorArray" -dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -w false -ci true -sn "out_tori" -ln "out_tori" -dt "bifData";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"torus_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"wall_geo\"\n                                                },\n                                                {\n                                                    \"metaName\": \"ground_geo\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n   "
		+ "                                         \"metaType\": \"string\",\n                                            \"metaValue\": \"0 960\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n                            \"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_tori"
		+ "\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 960\"\n                                        }\n                                    ]\n                                },\n                                {\n                                    \"metaName\": \"output1\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\"\n                                        },\n                                        {\n                     "
		+ "                       \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 960\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                        "
		+ "    \"metaValue\": \"13 - TET CANNON (ONE FRAME-1 TET TORUS + STAGGERED `initial_velocity`)\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"One torus is tetrahedralized ONCE on frame 1 (`compute_on_frame`), then reused by 6 `make_nedo_tet` nodes\\nwith staggered `start_frame` (1, 14, 28, 42, 56, 70), varied stiffness/density profiles, and `initial_velocity`\\nlaunching them into the wall so they squish, bounce, and pile up into each other!\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n             "
		+ "               \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop1\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1. FRAME-1 PREP & CACHING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                         "
		+ "   \"metaType\": \"string\",\n                            \"metaValue\": \"All 6 fired tori share ONE `tetrahedralize_mesh` computed once on frame 1 (0.0 ms/f after!).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#283898a8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 860 470\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop2\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                       "
		+ "     \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2. SOURCES & COLLIDERS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                         "
		+ "   \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1450 60 860 2025\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop3\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            "
		+ "\"metaType\": \"string\",\n                            \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28da9652\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2490 60 420 540\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop4\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string"
		+ "\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4. NEDO GPU SOLVER\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Warp CUDA Graph solver.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2835b073\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \""
		+ "metaType\": \"string\",\n                            \"metaValue\": \"3090 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\""
		+ ": \"standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28b0589c\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3690 60 1300 885\"\n                        }\n                    ]\n                }\n            ],\n            \"ports\": [\n                {\n                    \"portName\": \"torus_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"wall_g"
		+ "eo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"ground_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_tori\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],\n            \"compoundNodes\": [\n                {\n                    \"nodeName\": \"tetrahedralize_mesh\",\n                    \"nodeType\": \"Simulation::NeDO::tetrahedralize_mesh\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                    "
		+ "        \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_collider\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_collider\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"c0\",\n                            \"c1\"\n                        ]"
		+ "\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1500 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n                    \"nodeType\": "
		+ "\"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\",\n                            \"s1\",\n                            \"s2\",\n                            \"s3\",\n                            \"s4\",\n                            \"s5\"\n                        ],\n                        \"colliders\": [\n                            \"k0\"\n                        ],\n                        \"influences\": [],\n                        \"constraints\": []\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo"
		+ "_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:sources.s1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:sources.s2:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:sources.s3:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;"
		+ "Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:sources.s4:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:sources.s5:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:colliders.k0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simul"
		+ "ation::NeDO::make_nedo_collider;Simulation::Common::collider\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3140 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                    "
		+ "        \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1500 605\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet1\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n              "
		+ "              \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1500 1100\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet2\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n       "
		+ "                     \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1500 1595\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet3\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n"
		+ "                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet4\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"strin"
		+ "g\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 695\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"make_nedo_tet5\",\n                    \"nodeType\": \"Simulation::NeDO::make_nedo_tet\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": "
		+ "\"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 1190\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"merge_geometry\",\n                    \"nodeType\": \"Modeling::Common::merge_geometry\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\""
		+ ": \"update_mesh_normals\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 455\"\n                        }\n                    ]\n                },\n                {\n      "
		+ "              \"nodeName\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 200\"\n                        }\n                    ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".torus_geo\",\n                    \"target\": \"tetrahedralize_mesh.mesh\"\n                },\n                {\n                    \"source\": \"tetrahedralize_mesh.out_mesh\",\n                    \"target\": \"compute_on_frame.value_to_pull\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n          "
		+ "          \"target\": \"make_nedo_tet.geometry.m0\"\n                },\n                {\n                    \"source\": \"make_nedo_tet.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"make_nedo_tet1.geometry.m0\"\n                },\n                {\n                    \"source\": \"make_nedo_tet1.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s1\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"make_nedo_tet2.geometry.m0\"\n                },\n                {\n                    \"source\": \"make_nedo_tet2.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s2\"\n           "
		+ "     },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"make_nedo_tet3.geometry.m0\"\n                },\n                {\n                    \"source\": \"make_nedo_tet3.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s3\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"make_nedo_tet4.geometry.m0\"\n                },\n                {\n                    \"source\": \"make_nedo_tet4.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s4\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"make_nedo_tet5.geometry.m0\"\n                },\n                {\n                    \"source"
		+ "\": \"make_nedo_tet5.tet_source\",\n                    \"target\": \"simulate_nedo.sources.s5\"\n                },\n                {\n                    \"source\": \".wall_geo\",\n                    \"target\": \"make_nedo_collider.geometry.c0\"\n                },\n                {\n                    \"source\": \".ground_geo\",\n                    \"target\": \"make_nedo_collider.geometry.c1\"\n                },\n                {\n                    \"source\": \"make_nedo_collider.collider\",\n                    \"target\": \"simulate_nedo.colliders.k0\"\n                },\n                {\n                    \"source\": \"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.tet_mesh\",\n                    \"target\": \"merge_geometr"
		+ "y.geometry\"\n                },\n                {\n                    \"source\": \"merge_geometry.merged\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\",\n                    \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat.standard_surface\",\n                    \"target\": \"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\",\n                    \"target\": \".out_tori\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"tetrahedralize_mesh.tet_size_ratio\",\n                    \"valueType\": \"float\",\n               "
		+ "     \"value\": \"0.109999999f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.iterations\",\n                    \"valueType\": \"int\",\n                    \"value\": \"12L\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.25f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.initial_velocity\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"430f\",\n                        \"y\": \"125f\",\n                        \"z\": \"-20f\"\n                    }\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.mass_density\",\n                 "
		+ "   \"valueType\": \"float\",\n                    \"value\": \"500f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"10000f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.699999988f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.start_frame\",\n                    \"valueType\": \"float\",\n                    \"value\": \"14f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.initial_velocity\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"410f\",\n"
		+ "                        \"y\": \"145f\",\n                        \"z\": \"18f\"\n                    }\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"100f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"500f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.volume_preservation\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.349999994f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet1.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.400000006"
		+ "f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.start_frame\",\n                    \"valueType\": \"float\",\n                    \"value\": \"28f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.initial_velocity\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"450f\",\n                        \"y\": \"115f\",\n                        \"z\": \"-12f\"\n                    }\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1100f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.stiffness\",\n                    \"valueType\": \"float\",\n    "
		+ "                \"value\": \"100000f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.volume_preservation\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.419999987f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet2.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.699999988f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet3.start_frame\",\n                    \"valueType\": \"float\",\n                    \"value\": \"42f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet3.initial_velocity\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"425f\",\n             "
		+ "           \"y\": \"138f\",\n                        \"z\": \"24f\"\n                    }\n                },\n                {\n                    \"valueName\": \"make_nedo_tet3.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"500f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet3.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"10000f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet3.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.699999988f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet4.start_frame\",\n                    \"valueType\": \"float\",\n                    \"value\": \"56f\"\n                },\n   "
		+ "             {\n                    \"valueName\": \"make_nedo_tet4.initial_velocity\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"440f\",\n                        \"y\": \"120f\",\n                        \"z\": \"-24f\"\n                    }\n                },\n                {\n                    \"valueName\": \"make_nedo_tet4.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"100f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet4.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"500f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet4.volume_preservation\",\n                    \"valueType\": \"float\",\n                    \"va"
		+ "lue\": \"0.349999994f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet4.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.400000006f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet5.start_frame\",\n                    \"valueType\": \"float\",\n                    \"value\": \"70f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet5.initial_velocity\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"435f\",\n                        \"y\": \"135f\",\n                        \"z\": \"8f\"\n                    }\n                },\n                {\n                    \"valueName\": \"make_nedo_tet5.mass_density\",\n                    \"value"
		+ "Type\": \"float\",\n                    \"value\": \"1100f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet5.stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"100000f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet5.volume_preservation\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.419999987f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_tet5.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.699999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n"
		+ "                    \"valueName\": \"standard_surface_mat.base_color\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.939999998f\",\n                        \"y\": \"0.419999987f\",\n                        \"z\": \"0.159999996f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\""
		+ ",\n                    \"value\": \"0.300000012f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                }\n            ],\n            \"reservedNodeNames\": [\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    \"name\": \"output\"\n                },\n                {\n                    \"name\": \"output1\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.2.0.8\",\n                \"NeDO\": \"1.0.0\",\n                \"bif\": \"3.2.0.8\",\n                \"simulation\": \"3.2.0.8\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.2.0.8-202606111256-3f35fd9";
	setAttr -k on ".torus_geo";
	setAttr -k on ".wall_geo";
	setAttr -k on ".ground_geo";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "F67DB4EE-4F73-1E98-0A63-CB8E1B2613DE";
	setAttr -s 4 ".lnk";
	setAttr -s 4 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderSettings";
	rename -uid "5971FE58-418D-3CEB-F8BB-D88690EF3531";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".asp" -type "string" "UsdDefaultRenderSettings,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "79140588-41F0-EEEA-8AA6-24B8B739282F";
createNode displayLayer -n "defaultLayer";
	rename -uid "3934F6B3-4E97-6F91-B7A1-51922AF2AA52";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "C34DABE6-4922-2BAF-9983-66B9B60629F9";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "2368697D-43CE-EEF4-0C07-ED92C509A7C7";
	setAttr ".g" yes;
createNode standardSurface -n "wall_mat";
	rename -uid "8C8498F1-4550-347B-2246-CFAF92B11A69";
	setAttr ".bc" -type "float3" 0.28 0.30000001 0.34 ;
	setAttr ".sr" 0.5;
createNode shadingEngine -n "wall_matSG";
	rename -uid "0B6F0453-42FB-9F2C-4424-73B23466584F";
	setAttr ".ihi" 0;
	setAttr -s 2 ".dsm";
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo1";
	rename -uid "EDCEBDDA-4880-F679-568F-DC8F1F7CE02E";
createNode standardSurface -n "barrel_mat";
	rename -uid "FB6A37B2-42A1-9D02-6165-F7A8B0531791";
	setAttr ".bc" -type "float3" 0.18000001 0.2 0.23999999 ;
	setAttr ".sr" 0.30000001192092896;
createNode shadingEngine -n "barrel_matSG";
	rename -uid "71D5C633-4D7A-0EB5-67D9-4591A00BD299";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo2";
	rename -uid "BA248E53-4225-46A2-F431-3E8D9DAE99A7";
createNode polyTorus -n "polyTorus1";
	rename -uid "A7E2DF65-4E1F-21C2-22E2-DAAA110F1E21";
	setAttr ".r" 14;
	setAttr ".sr" 5.5;
	setAttr ".sa" 18;
	setAttr ".sh" 12;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "3D8BF3B8-4290-3272-8339-FDA3E3410044";
	setAttr ".txf" -type "matrix" 0.93969262078590843 0.34202014332566871 0 0 -0.34202014332566871 0.93969262078590843 0 0
		 0 0 1 0 -110 62 0 1;
createNode polyCylinder -n "polyCylinder1";
	rename -uid "CB52115F-44D4-59C5-ADE0-26B853354000";
	setAttr ".ax" -type "double3" 1 0.25 0 ;
	setAttr ".r" 22;
	setAttr ".h" 45;
createNode polyCube -n "polyCube1";
	rename -uid "E4FC9139-46A3-BA83-989B-DABD54117751";
	setAttr ".w" 14;
	setAttr ".h" 140;
	setAttr ".d" 180;
createNode polyPlane -n "polyPlane1";
	rename -uid "E4895977-44C2-8D02-543C-CFBCDAB29998";
	setAttr ".w" 500;
	setAttr ".h" 400;
	setAttr ".sw" 4;
	setAttr ".sh" 4;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "8E73A46A-43B5-77DF-C316-2495B7AFB4AA";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "71D220E6-4C53-59C0-3ACB-7E9F925ABCFF";
	setAttr ".b" -type "string" "playbackOptions -min 1 -max 150 -ast 1 -aet 150 ";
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
connectAttr "transformGeometry1.og" "torus_proto_inShape.i";
connectAttr "polyCylinder1.out" "launcher_barrel_vizShape.i";
connectAttr "polyCube1.out" "impact_wallShape.i";
connectAttr "polyPlane1.out" "ground_planeShape.i";
connectAttr ":time1.o" "nedo_tet_cannon_graphShape.Simulation__time";
connectAttr "torus_proto_inShape.w" "nedo_tet_cannon_graphShape.torus_geo";
connectAttr "impact_wallShape.w" "nedo_tet_cannon_graphShape.wall_geo";
connectAttr "ground_planeShape.w" "nedo_tet_cannon_graphShape.ground_geo";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "wall_matSG.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "barrel_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "wall_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "barrel_matSG.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "wall_mat.oc" "wall_matSG.ss";
connectAttr "impact_wallShape.iog" "wall_matSG.dsm" -na;
connectAttr "ground_planeShape.iog" "wall_matSG.dsm" -na;
connectAttr "wall_matSG.msg" "materialInfo1.sg";
connectAttr "barrel_mat.oc" "barrel_matSG.ss";
connectAttr "launcher_barrel_vizShape.iog" "barrel_matSG.dsm" -na;
connectAttr "barrel_matSG.msg" "materialInfo2.sg";
connectAttr "polyTorus1.out" "transformGeometry1.ig";
connectAttr "wall_matSG.pa" ":renderPartition.st" -na;
connectAttr "barrel_matSG.pa" ":renderPartition.st" -na;
connectAttr "wall_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "barrel_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "torus_proto_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_tet_cannon_graphShape.iog" ":initialShadingGroup.dsm" -na;
// End of 13_tet_cannon_inherited_velocity.ma
