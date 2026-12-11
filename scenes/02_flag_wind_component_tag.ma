//Maya ASCII 2027 scene
//Name: 02_flag_wind_component_tag.ma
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
fileInfo "UUID" "D0D154C7-4785-5DBC-BA29-128685E78B8D";
createNode transform -s -n "persp";
	rename -uid "3179695F-4EEF-EF2A-12F9-92A9CA716F3B";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 90 145 290 ;
	setAttr ".r" -type "double3" -4.9241976357697954 1.9749340108816169 -3.9235320854208427e-12 ;
createNode camera -s -n "perspShape" -p "persp";
	rename -uid "AA30D673-4FBB-34FE-E237-A8A84BD00274";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".coi" 44.82186966202994;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	rename -uid "0AB7A442-4F0C-3968-F219-29B0036891CC";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 1000.1 0 ;
	setAttr ".r" -type "double3" -90 0 0 ;
createNode camera -s -n "topShape" -p "top";
	rename -uid "3C35071A-420D-08C4-DB59-7EB8333DE41D";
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
	rename -uid "4F124870-4C7D-E06B-D149-99913E94A3C9";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 1000.1 ;
createNode camera -s -n "frontShape" -p "front";
	rename -uid "97859261-459E-07E3-05A6-DDBF420BEFC2";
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
	rename -uid "08811A59-48E9-9BB2-A8B1-6899080016A3";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 1000.1 0 0 ;
	setAttr ".r" -type "double3" 0 90 0 ;
createNode camera -s -n "sideShape" -p "side";
	rename -uid "65296BA8-4CDB-F247-FFC9-2A8E2D37124A";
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
	rename -uid "566AE5F5-46B0-05B9-9CA2-B38BDFB57F83";
createNode transform -n "flag_in" -p "inputs_grp";
	rename -uid "4FB1E426-41E7-CAAC-A9F2-69998A91977F";
	setAttr ".v" no;
	setAttr ".rp" -type "double3" 82 130 0 ;
	setAttr ".sp" -type "double3" 82 130 0 ;
createNode mesh -n "flag_inShape" -p "flag_in";
	rename -uid "0EA2CE5E-4488-8045-73D3-D69874059F52";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".gtag[0].gtagnm" -type "string" "pin_mast";
	setAttr ".gtag[0].gtagcmp" -type "componentList" 19 "vtx[0]" "vtx[33]" "vtx[66]" "vtx[99]" "vtx[132]" "vtx[165]" "vtx[198]" "vtx[231]" "vtx[264]" "vtx[297]" "vtx[330]" "vtx[363]" "vtx[396]" "vtx[429]" "vtx[462]" "vtx[495]" "vtx[528]" "vtx[561]" "vtx[594]";
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcc" -type "string" "Diffuse";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".ndt" 0;
createNode transform -n "colliders_grp";
	rename -uid "CF154C76-4E44-4022-12D5-D39A3916D592";
createNode transform -n "flagpole" -p "colliders_grp";
	rename -uid "0B96A994-49AE-1031-1172-CF8074185FA4";
	setAttr ".t" -type "double3" 0 95 0 ;
createNode mesh -n "flagpoleShape" -p "flagpole";
	rename -uid "FBEFFA19-4FFD-99B5-ED70-5F824FBBC15A";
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
	rename -uid "E3D536E4-4ECE-BC6C-A410-D6BB79E5B63C";
createNode transform -n "nedo_flag_graph" -p "sim_grp";
	rename -uid "ED397EF2-4965-292B-7615-C39BF0AD9B63";
createNode bifrostGraphShape -n "nedo_flag_graphShape" -p "nedo_flag_graph";
	rename -uid "7BC5C87B-4224-EBB4-45AC-649B127F87B2";
	addAttr -r false -ci true -k true -sn "flag_geo" -ln "flag_geo" -dt "bifData" -dt "vectorArray" 
		-dt "doubleArray" -dt "nurbsCurve" -dt "mesh";
	addAttr -w false -ci true -sn "out_flag" -ln "out_flag" -dt "bifData";
	addAttr -r false -ci true -k true -sn "Simulation__time" -ln "Simulation__time" 
		-ct "jobport_node_attribute" -at "time";
	setAttr -k off ".v";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
	setAttr ".sc" -type "string" (
		"{\n    \"header\": {\n        \"metadata\": [\n            {\n                \"metaName\": \"adskFileFormatVersion\",\n                \"metaValue\": \"100L\"\n            }\n        ]\n    },\n    \"namespaces\": [],\n    \"types\": [],\n    \"compounds\": [\n        {\n            \"name\": \"BifrostGraph\",\n            \"metadata\": [\n                {\n                    \"metaName\": \"internal\",\n                    \"metaValue\": \"true\"\n                },\n                {\n                    \"metaName\": \"io_nodes\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"io_inodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"input\",\n                                    \"metadata\": [\n                                       "
		+ " {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"flag_geo\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"0 758\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        },\n                        {\n                            "
		+ "\"metaName\": \"io_onodes\",\n                            \"metadata\": [\n                                {\n                                    \"metaName\": \"output\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\",\n                                            \"metadata\": [\n                                                {\n                                                    \"metaName\": \"out_flag\"\n                                                }\n                                            ]\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                    "
		+ "        \"metaValue\": \"5170 758\"\n                                        }\n                                    ]\n                                },\n                                {\n                                    \"metaName\": \"output1\",\n                                    \"metadata\": [\n                                        {\n                                            \"metaName\": \"io_ports\"\n                                        },\n                                        {\n                                            \"metaName\": \"LayoutPos\",\n                                            \"metaType\": \"string\",\n                                            \"metaValue\": \"5170 758\"\n                                        }\n                                    ]\n                                }\n                            ]\n                        }"
		+ "\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"02 - WIND-BLOWN FLAG WITH MAYA COMPONENT TAG\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Outdoor flag pinned along the mast using Maya Component Tag `pin_mast` (exported as `point_pi"
		+ "n_mast_tag`) and driven by `wind_influence` + `turbulence_influence`.\\n- Both influences run inside CUDA Graph capture via fixed-address GPU buffers (~35-40 FPS).\\n- Self-collision is turned off (`enable_self_collision = false`) for maximum preview speed.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#386c5ce7\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"0 -270 2100 250\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop1\",\n                    \"metadata\": [\n            "
		+ "            {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1. FRAME-1 PREP & CACHING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"`get_component_tag('point_pin_mast_tag')` is wrapped in `compute_on_frame` so Maya tag I/O runs ONCE on frame 1 (0.0 ms/f after).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"me"
		+ "taType\": \"string\",\n                            \"metaValue\": \"#283898a8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"410 60 1300 420\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop2\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2. SOURCES & "
		+ "COLLIDERS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Tweak Material Sliders, Weight Maps & Collider Sign Mode here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#284a86e8\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1890 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop3\",\n                    \"m"
		+ "etadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3. CONSTRAINTS, FORCES & SETTINGS\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Adjust Constraints, Bifrost Influences, Substeps & Iterations here.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n     "
		+ "                       \"metaValue\": \"#28da9652\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2490 60 420 1545\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop4\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4. NEDO GPU SOLVER\"\n                  "
		+ "      },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"PyTorch + Warp CUDA Graph solver.\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#2835b073\"\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3090 60 420 630\"\n                        }\n                    ]\n                },\n                {\n                    \"metaName\": \"backdrop5\",\n                    \"metadata\": [\n                        {\n                   "
		+ "         \"metaName\": \"type\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"backdrop\"\n                        },\n                        {\n                            \"metaName\": \"title\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"5. NATIVE VIEWPORT SHADING\"\n                        },\n                        {\n                            \"metaName\": \"text\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).\"\n                        },\n                        {\n                            \"metaName\": \"color\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"#28b0589c\""
		+ "\n                        },\n                        {\n                            \"metaName\": \"coords\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3690 60 1300 885\"\n                        }\n                    ]\n                }\n            ],\n            \"ports\": [\n                {\n                    \"portName\": \"flag_geo\",\n                    \"portDirection\": \"input\",\n                    \"portType\": \"Object\"\n                },\n                {\n                    \"portName\": \"out_flag\",\n                    \"portDirection\": \"output\",\n                    \"portType\": \"Object\"\n                }\n            ],\n            \"compoundNodes\": [\n                {\n                    \"nodeName\": \"make_nedo_cloth\",\n                    \"nodeType\": \"Simulation::NeDO::make_ned"
		+ "o_cloth\",\n                    \"fanInPortNames\": {\n                        \"geometry\": [\n                            \"m0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:geometry.m0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Common::vary_source_property\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1940 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_pin_constraint\",\n                    \"nodeType\": \"Simulation::N"
		+ "eDO::nedo_pin_constraint\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"wind_influence\",\n                    \"nodeType\": \"Simulation::Influence::wind_influence\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 535\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"turbulence_influence\",\n                    \"nodeType"
		+ "\": \"Simulation::Influence::turbulence_influence\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 870\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"nedo_solver_settings\",\n                    \"nodeType\": \"Simulation::NeDO::nedo_solver_settings\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"2540 1205\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"simulate_nedo\",\n     "
		+ "               \"nodeType\": \"Simulation::NeDO::simulate_nedo\",\n                    \"fanInPortNames\": {\n                        \"sources\": [\n                            \"s0\"\n                        ],\n                        \"colliders\": [],\n                        \"influences\": [\n                            \"i0\",\n                            \"i1\"\n                        ],\n                        \"constraints\": [\n                            \"c0\"\n                        ]\n                    },\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"portMetadata:sources.s0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet\"\n                        },\n                     "
		+ "   {\n                            \"metaName\": \"portMetadata:influences.i0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Influence::wind_influence;Simulation::Influence::drag_influence;Simulation::Influence::turbulence_influence;Simulation::Influence::gravity_influence;Simulation::Influence::ground_plane_influence\"\n                        },\n                        {\n                            \"metaName\": \"portMetadata:influences.i1:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::Influence::wind_influence;Simulation::Influence::drag_influence;Simulation::Influence::turbulence_influence;Simulation::Influence::gravity_influence;Simulation::Influence::ground_plane_influence\"\n                        },\n               "
		+ "         {\n                            \"metaName\": \"portMetadata:constraints.c0:quick_create\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint\"\n                        },\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3140 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_from_array\",\n                    \"nodeType\": \"Core::Array::get_from_array\",\n                    \"metadata\": [\n                        {\n                            \"metaNa"
		+ "me\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"3740 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"get_component_tag\",\n                    \"nodeType\": \"Geometry::Tags::get_component_tag\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"460 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"to_int\",\n                    \"nodeType\": \"Core::Type_Conversion::to_int\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": "
		+ "\"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"900 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"compute_on_frame\",\n                    \"nodeType\": \"Simulation::Common::compute_on_frame\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"1340 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"update_mesh_normals\",\n                    \"nodeType\": \"Geometry::Mesh::update_mesh_normals\",\n                    \"metadata\": [\n                        {\n                           "
		+ " \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 200\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"standard_surface_mat\",\n                    \"nodeType\": \"Rendering::Materials::standard_surface_mat\",\n                    \"metadata\": [\n                        {\n                            \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4180 455\"\n                        }\n                    ]\n                },\n                {\n                    \"nodeName\": \"assign_material\",\n                    \"nodeType\": \"Rendering::Materials::assign_material\",\n                    \"metadata\": [\n                        {\n   "
		+ "                         \"metaName\": \"LayoutPos\",\n                            \"metaType\": \"string\",\n                            \"metaValue\": \"4620 200\"\n                        }\n                    ]\n                }\n            ],\n            \"connections\": [\n                {\n                    \"source\": \".flag_geo\",\n                    \"target\": \"get_component_tag.geometry\"\n                },\n                {\n                    \"source\": \"get_component_tag.tag_indices\",\n                    \"target\": \"to_int.from\"\n                },\n                {\n                    \"source\": \"to_int.int\",\n                    \"target\": \"compute_on_frame.value_to_pull\"\n                },\n                {\n                    \"source\": \"compute_on_frame.cached_value\",\n                    \"target\": \"nedo_pin_constraint.vertex_indic"
		+ "es\"\n                },\n                {\n                    \"source\": \".flag_geo\",\n                    \"target\": \"make_nedo_cloth.geometry.m0\"\n                },\n                {\n                    \"source\": \"make_nedo_cloth.cloth_source\",\n                    \"target\": \"simulate_nedo.sources.s0\"\n                },\n                {\n                    \"source\": \"wind_influence.out_influence\",\n                    \"target\": \"simulate_nedo.influences.i0\"\n                },\n                {\n                    \"source\": \"turbulence_influence.out_influence\",\n                    \"target\": \"simulate_nedo.influences.i1\"\n                },\n                {\n                    \"source\": \"nedo_pin_constraint.constraint\",\n                    \"target\": \"simulate_nedo.constraints.c0\"\n                },\n                {\n             "
		+ "       \"source\": \"nedo_solver_settings.solver_settings\",\n                    \"target\": \"simulate_nedo.settings\"\n                },\n                {\n                    \"source\": \"simulate_nedo.cloth_mesh\",\n                    \"target\": \"get_from_array.array\"\n                },\n                {\n                    \"source\": \"get_from_array.value\",\n                    \"target\": \"update_mesh_normals.mesh\"\n                },\n                {\n                    \"source\": \"update_mesh_normals.out_mesh\",\n                    \"target\": \"assign_material.geometry\"\n                },\n                {\n                    \"source\": \"standard_surface_mat.standard_surface\",\n                    \"target\": \"assign_material.surface_material\"\n                },\n                {\n                    \"source\": \"assign_material.out_geometry\","
		+ "\n                    \"target\": \".out_flag\"\n                }\n            ],\n            \"values\": [\n                {\n                    \"valueName\": \"make_nedo_cloth.mass_density\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.119999997f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.stretch_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"80f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.area_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"80f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.bend_stiffness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.000500000024"
		+ "f\"\n                },\n                {\n                    \"valueName\": \"make_nedo_cloth.friction\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.400000006f\"\n                },\n                {\n                    \"valueName\": \"wind_influence.wind_speed\",\n                    \"valueType\": \"float\",\n                    \"value\": \"18f\"\n                },\n                {\n                    \"valueName\": \"wind_influence.wind_direction\",\n                    \"valueType\": \"Math::float3\",\n                    \"value\": {\n                        \"x\": \"1f\",\n                        \"y\": \"0.100000001f\",\n                        \"z\": \"0.150000006f\"\n                    }\n                },\n                {\n                    \"valueName\": \"wind_influence.drag\",\n                    \"valueType\": \"floa"
		+ "t\",\n                    \"value\": \"0.200000003f\"\n                },\n                {\n                    \"valueName\": \"turbulence_influence.turbulence\",\n                    \"valueType\": \"float\",\n                    \"value\": \"8f\"\n                },\n                {\n                    \"valueName\": \"turbulence_influence.frequency\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.0250000004f\"\n                },\n                {\n                    \"valueName\": \"turbulence_influence.drag\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.substeps\",\n                    \"valueType\": \"int\",\n                    \"value\": \"8L\"\n                },\n                {\n              "
		+ "      \"valueName\": \"nedo_solver_settings.damping\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1.5f\"\n                },\n                {\n                    \"valueName\": \"nedo_solver_settings.enable_self_collision\",\n                    \"valueType\": \"bool\",\n                    \"value\": \"false\"\n                },\n                {\n                    \"valueName\": \"get_component_tag.tag\",\n                    \"valueType\": \"string\",\n                    \"value\": \"point_pin_mast_tag\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base\",\n                    \"valueType\": \"float\",\n                    \"value\": \"1f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.base_color\",\n                    \"valueType\": "
		+ "\"Math::float3\",\n                    \"value\": {\n                        \"x\": \"0.860000014f\",\n                        \"y\": \"0.219999999f\",\n                        \"z\": \"0.180000007f\"\n                    }\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.metalness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.449999988f\"\n                },\n                {\n                    \"valueName\": \"standard_surface_mat.specular_roughness\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0.550000012f\"\n                },\n                {\n                 "
		+ "   \"valueName\": \"standard_surface_mat.emission\",\n                    \"valueType\": \"float\",\n                    \"value\": \"0f\"\n                }\n            ],\n            \"reservedNodeNames\": [\n                {\n                    \"name\": \"input\"\n                },\n                {\n                    \"name\": \"output\"\n                },\n                {\n                    \"name\": \"output1\"\n                }\n            ],\n            \"libraryDependencies\": {\n                \"Amino\": \"3.2.0.8\",\n                \"NeDO\": \"1.0.0\",\n                \"bif\": \"3.2.0.8\",\n                \"fields\": \"3.2.0.8\",\n                \"simulation\": \"3.2.0.8\"\n            }\n        }\n    ]\n}"
	);
	setAttr ".rfg" -type "string" "";
	setAttr ".dirtyFlag" yes;
	setAttr ".pinnedNode" -type "string" "";
	setAttr ".bifrostSavedVersion" -type "string" "3.2.0.8-202606111256-3f35fd9";
	setAttr -k on ".flag_geo";
	setAttr -k on ".Simulation__time";
createNode lightLinker -s -n "lightLinker1";
	rename -uid "1DBA600F-4982-35AE-20D7-3FBB0307BCE0";
	setAttr -s 3 ".lnk";
	setAttr -s 3 ".slnk";
createNode UsdDefaultSettings -n "UsdDefaultRenderSettings";
	rename -uid "FCAB4DE8-4107-8DC9-59F4-AE9C4B5F8D3E";
	setAttr ".srl" -type "string" "#usda 1.0\n(\n    renderSettingsPrimPath = \"/Render/SceneRenderSettings\"\n)\n\ndef Scope \"Render\"\n{\n    def RenderSettings \"SceneRenderSettings\"\n    {\n        custom string adskUsd:externalCamera = \"|persp\" (\n            displayName = \"External Camera\"\n        )\n        rel products = </Render/BeautyProduct>\n    }\n\n    def RenderVar \"color\"\n    {\n        uniform string sourceName = \"color\"\n    }\n\n    def RenderProduct \"BeautyProduct\"\n    {\n        rel orderedVars = </Render/color>\n        token productName = \"./default.png\"\n    }\n}\n\n";
	setAttr ".ssl" -type "string" "#usda 1.0\n\n";
	setAttr ".asp" -type "string" "UsdDefaultRenderSettings,/Render/SceneRenderSettings";
lockNode -l 1 ;
createNode displayLayerManager -n "layerManager";
	rename -uid "DCCFD140-4B1C-D5A4-2586-A094319256C7";
createNode displayLayer -n "defaultLayer";
	rename -uid "5F647653-4731-38A9-258D-78A3706C5B47";
	setAttr ".ufem" -type "stringArray" 0  ;
createNode renderLayerManager -n "renderLayerManager";
	rename -uid "71474E97-479C-3F57-5C45-1AB4F148AFCD";
createNode renderLayer -n "defaultRenderLayer";
	rename -uid "CEB6F000-4184-82CA-2948-948FBB1A70E3";
	setAttr ".g" yes;
createNode standardSurface -n "pole_mat";
	rename -uid "E3CCF2B7-4C3A-C7C3-425E-75B7BC6594D0";
	setAttr ".bc" -type "float3" 0.44999999 0.47 0.5 ;
	setAttr ".sr" 0.30000001192092896;
createNode shadingEngine -n "pole_matSG";
	rename -uid "F1EC9919-4244-CD9D-4B1B-56BA995ADD10";
	setAttr ".ihi" 0;
	setAttr ".ro" yes;
createNode materialInfo -n "materialInfo1";
	rename -uid "C0C88883-4482-47EA-E19D-3CA6B4DE1891";
createNode polyPlane -n "polyPlane1";
	rename -uid "ACF90785-4C6E-8DC6-99C5-BFA030C52070";
	setAttr ".ax" -type "double3" 0 0 1 ;
	setAttr ".w" 160;
	setAttr ".h" 90;
	setAttr ".sw" 32;
	setAttr ".sh" 18;
createNode transformGeometry -n "transformGeometry1";
	rename -uid "5EFF3299-42E3-11DF-14AF-67A0E785BB78";
	setAttr ".txf" -type "matrix" 1 0 0 0 0 1 0 0 0 0 1 0 82 130 0 1;
createNode polyCylinder -n "polyCylinder1";
	rename -uid "FC9F369C-4540-8C2C-82F9-4DBA081EEB46";
	setAttr ".r" 2;
	setAttr ".h" 190;
	setAttr ".sa" 16;
createNode script -n "uiConfigurationScriptNode";
	rename -uid "52F1C039-4567-87E1-7C35-68A3A56980FE";
	setAttr ".b" -type "string" "// Maya Mel UI Configuration File.\n// No UI generated in batch mode.\n";
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	rename -uid "C9785A57-4778-EA37-466D-3BA6C019F539";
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
connectAttr "transformGeometry1.og" "flag_inShape.i";
connectAttr "polyCylinder1.out" "flagpoleShape.i";
connectAttr ":time1.o" "nedo_flag_graphShape.Simulation__time";
connectAttr "flag_inShape.w" "nedo_flag_graphShape.flag_geo";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" "pole_matSG.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" "pole_matSG.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr "pole_mat.oc" "pole_matSG.ss";
connectAttr "flagpoleShape.iog" "pole_matSG.dsm" -na;
connectAttr "pole_matSG.msg" "materialInfo1.sg";
connectAttr "polyPlane1.out" "transformGeometry1.ig";
connectAttr "pole_matSG.pa" ":renderPartition.st" -na;
connectAttr "pole_mat.msg" ":defaultShaderList1.s" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
connectAttr "flag_inShape.iog" ":initialShadingGroup.dsm" -na;
connectAttr "nedo_flag_graphShape.iog" ":initialShadingGroup.dsm" -na;
// End of 02_flag_wind_component_tag.ma
