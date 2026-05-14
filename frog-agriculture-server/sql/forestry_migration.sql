
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- =============================================
-- 创建林业模块表（14张）
-- =============================================

-- ----------------------------
-- 1. forest_land_clearing 林地清理
-- ----------------------------
CREATE TABLE `forest_land_clearing` (
  `clearing_id` bigint NOT NULL AUTO_INCREMENT COMMENT '清理ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `clearing_method` varchar(20) DEFAULT NULL COMMENT '清理方式（全面清理/带状清理/块状清理）',
  `start_date` date DEFAULT NULL COMMENT '开始日期',
  `end_date` date DEFAULT NULL COMMENT '结束日期',
  `clearing_area` decimal(10,2) DEFAULT NULL COMMENT '清理面积（亩）',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(50) DEFAULT NULL COMMENT '监管人员',
  `clearing_images` varchar(1000) DEFAULT NULL COMMENT '现场照片',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`clearing_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='林地清理表';

-- ----------------------------
-- 2. forest_site_preparation 整地挖穴
-- ----------------------------
CREATE TABLE `forest_site_preparation` (
  `preparation_id` bigint NOT NULL AUTO_INCREMENT COMMENT '整地挖穴ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `hole_spec` varchar(30) DEFAULT NULL COMMENT '穴规格（长×宽×深cm）',
  `hole_density` int DEFAULT NULL COMMENT '穴密度（穴/亩）',
  `total_holes` int DEFAULT NULL COMMENT '总穴数',
  `start_date` date DEFAULT NULL COMMENT '开始日期',
  `end_date` date DEFAULT NULL COMMENT '结束日期',
  `base_fertilizer_type` varchar(50) DEFAULT NULL COMMENT '基肥类型',
  `base_fertilizer_amount` decimal(10,2) DEFAULT NULL COMMENT '基肥用量（斤/穴）',
  `backfill_soil` varchar(10) DEFAULT NULL COMMENT '回填土方式',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(50) DEFAULT NULL COMMENT '监管人员',
  `preparation_images` varchar(1000) DEFAULT NULL COMMENT '现场照片',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`preparation_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='整地挖穴表';

-- ----------------------------
-- 3. forest_planting 苗木栽植
-- ----------------------------
CREATE TABLE `forest_planting` (
  `planting_id` bigint NOT NULL AUTO_INCREMENT COMMENT '栽植ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `species_id` bigint DEFAULT NULL COMMENT '树种ID',
  `species_name` varchar(50) DEFAULT NULL COMMENT '树种名称',
  `seedling_type` varchar(20) DEFAULT NULL COMMENT '苗木类型（裸根苗/容器苗/扦插苗）',
  `seedling_age` varchar(20) DEFAULT NULL COMMENT '苗龄',
  `seedling_count` int DEFAULT NULL COMMENT '苗木数量',
  `planting_start_date` date DEFAULT NULL COMMENT '栽植开始日期',
  `planting_end_date` date DEFAULT NULL COMMENT '栽植结束日期',
  `planting_method` varchar(30) DEFAULT NULL COMMENT '栽植方式（植苗/直播/分殖）',
  `row_spacing` decimal(10,2) DEFAULT NULL COMMENT '行距（m）',
  `plant_spacing` decimal(10,2) DEFAULT NULL COMMENT '株距（m）',
  `planting_density` int DEFAULT NULL COMMENT '栽植密度（株/亩）',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(50) DEFAULT NULL COMMENT '监管人员',
  `planting_images` varchar(1000) DEFAULT NULL COMMENT '现场照片',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`planting_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_species_id` (`species_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='苗木栽植表';

-- ----------------------------
-- 4. forest_afforestation_plan 造林计划
-- ----------------------------
CREATE TABLE `forest_afforestation_plan` (
  `plan_id` bigint NOT NULL AUTO_INCREMENT COMMENT '计划ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `species_id` bigint DEFAULT NULL COMMENT '树种ID',
  `species_name` varchar(50) DEFAULT NULL COMMENT '树种名称',
  `afforestation_mode` varchar(30) DEFAULT NULL COMMENT '造林模式（纯林/混交林）',
  `mixed_species` varchar(200) DEFAULT NULL COMMENT '混交树种',
  `mixed_ratio` varchar(20) DEFAULT NULL COMMENT '混交比例',
  `planting_density` int DEFAULT NULL COMMENT '设计密度（株/亩）',
  `row_spacing` decimal(10,2) DEFAULT NULL COMMENT '设计行距（m）',
  `plant_spacing` decimal(10,2) DEFAULT NULL COMMENT '设计株距（m）',
  `plan_year` int DEFAULT NULL COMMENT '计划造林年度',
  `plan_season` varchar(10) DEFAULT NULL COMMENT '计划造林季节',
  `plan_images` varchar(1000) DEFAULT NULL COMMENT '设计图纸',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`plan_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_species_id` (`species_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='造林计划表';

-- ----------------------------
-- 5. forest_tending_fertilization 抚育施肥
-- ----------------------------
CREATE TABLE `forest_tending_fertilization` (
  `tending_id` bigint NOT NULL AUTO_INCREMENT COMMENT '抚育ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `tending_type` varchar(20) DEFAULT NULL COMMENT '抚育类型（幼林抚育/中龄林抚育）',
  `tending_method` varchar(30) DEFAULT NULL COMMENT '抚育方式（松土/除草/施肥/灌溉）',
  `operation_date_start` date DEFAULT NULL COMMENT '作业开始日期',
  `operation_date_end` date DEFAULT NULL COMMENT '作业结束日期',
  `fertilizer_type` varchar(50) DEFAULT NULL COMMENT '肥料类型',
  `fertilizer_amount` decimal(10,2) DEFAULT NULL COMMENT '用肥量（斤/亩）',
  `fertilization_method` varchar(30) DEFAULT NULL COMMENT '施肥方式（穴施/沟施/撒施）',
  `irrigation_amount` decimal(10,2) DEFAULT NULL COMMENT '灌溉量（吨/亩）',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(50) DEFAULT NULL COMMENT '监管人员',
  `tending_images` varchar(1000) DEFAULT NULL COMMENT '现场照片',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`tending_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='抚育施肥表';

-- ----------------------------
-- 6. forest_weeding_brush 除草割灌
-- ----------------------------
CREATE TABLE `forest_weeding_brush` (
  `weeding_id` bigint NOT NULL AUTO_INCREMENT COMMENT '除草割灌ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `weeding_type` varchar(20) DEFAULT NULL COMMENT '作业类型（除草/割灌/除草+割灌）',
  `weeding_method` varchar(20) DEFAULT NULL COMMENT '作业方式（人工/机械/化学）',
  `start_date` date DEFAULT NULL COMMENT '开始日期',
  `end_date` date DEFAULT NULL COMMENT '结束日期',
  `material_id` bigint DEFAULT NULL COMMENT '农资ID（除草剂）',
  `herbicide_name` varchar(50) DEFAULT NULL COMMENT '除草剂名称',
  `herbicide_amount` decimal(10,2) DEFAULT NULL COMMENT '除草剂用量',
  `is_dilution` char(1) DEFAULT '0' COMMENT '是否二次稀释（0否 1是）',
  `spray_tool` varchar(30) DEFAULT NULL COMMENT '喷施工具',
  `water_amount` decimal(10,2) DEFAULT NULL COMMENT '用水量（斤/公顷）',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(50) DEFAULT NULL COMMENT '监管人员',
  `weeding_images` varchar(1000) DEFAULT NULL COMMENT '现场照片',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`weeding_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`),
  KEY `idx_material_id` (`material_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='除草割灌表';

-- ----------------------------
-- 7. forest_pest_control 病虫害防治
-- ----------------------------
CREATE TABLE `forest_pest_control` (
  `control_id` bigint NOT NULL AUTO_INCREMENT COMMENT '防治ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `pest_type` varchar(50) DEFAULT NULL COMMENT '病虫害类型',
  `pest_name` varchar(50) DEFAULT NULL COMMENT '病虫害名称',
  `damage_level` varchar(10) DEFAULT NULL COMMENT '危害程度（轻/中/重）',
  `damage_area` decimal(10,2) DEFAULT NULL COMMENT '受害面积（亩）',
  `control_method` varchar(30) DEFAULT NULL COMMENT '防治方式（生物/化学/物理/综合）',
  `control_times` int DEFAULT NULL COMMENT '第几次防治',
  `operation_date_start` date DEFAULT NULL COMMENT '作业开始日期',
  `operation_date_end` date DEFAULT NULL COMMENT '作业结束日期',
  `material_id` bigint DEFAULT NULL COMMENT '药剂ID',
  `pesticide_name` varchar(50) DEFAULT NULL COMMENT '药剂名称',
  `pesticide_amount` decimal(10,2) DEFAULT NULL COMMENT '药剂用量',
  `is_dilution` char(1) DEFAULT '0' COMMENT '是否二次稀释（0否 1是）',
  `dilution_images` varchar(1000) DEFAULT NULL COMMENT '稀释照片',
  `spray_tool` varchar(30) DEFAULT NULL COMMENT '喷施工具',
  `water_amount` decimal(10,2) DEFAULT NULL COMMENT '用水量（斤/公顷）',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(50) DEFAULT NULL COMMENT '监管人员',
  `control_images` varchar(1000) DEFAULT NULL COMMENT '现场照片',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际防治面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`control_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`),
  KEY `idx_material_id` (`material_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='病虫害防治表';

-- ----------------------------
-- 8. forest_pruning 修枝整形
-- ----------------------------
CREATE TABLE `forest_pruning` (
  `pruning_id` bigint NOT NULL AUTO_INCREMENT COMMENT '修枝ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `pruning_type` varchar(20) DEFAULT NULL COMMENT '修枝类型（整形修枝/抚育修枝/卫生修枝）',
  `pruning_height` decimal(10,2) DEFAULT NULL COMMENT '修枝高度（m）',
  `start_date` date DEFAULT NULL COMMENT '开始日期',
  `end_date` date DEFAULT NULL COMMENT '结束日期',
  `tool_type` varchar(30) DEFAULT NULL COMMENT '使用工具',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(50) DEFAULT NULL COMMENT '监管人员',
  `pruning_images` varchar(1000) DEFAULT NULL COMMENT '现场照片',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`pruning_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='修枝整形表';

-- ----------------------------
-- 9. forest_survival_check 成活率调查
-- ----------------------------
CREATE TABLE `forest_survival_check` (
  `check_id` bigint NOT NULL AUTO_INCREMENT COMMENT '调查ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `sample_count` int DEFAULT NULL COMMENT '样方数量',
  `sample_area` decimal(10,2) DEFAULT NULL COMMENT '样方面积（㎡）',
  `total_planted` int DEFAULT NULL COMMENT '总栽植株数',
  `survived_count` int DEFAULT NULL COMMENT '成活株数',
  `survival_rate` decimal(5,2) DEFAULT NULL COMMENT '成活率（%）',
  `death_cause` varchar(200) DEFAULT NULL COMMENT '死亡原因分析',
  `replant_needed` char(1) DEFAULT '0' COMMENT '是否需要补植（0否 1是）',
  `replant_count` int DEFAULT NULL COMMENT '建议补植株数',
  `surveyor` varchar(50) DEFAULT NULL COMMENT '调查人',
  `survey_date` date DEFAULT NULL COMMENT '调查日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `images` varchar(1000) DEFAULT NULL COMMENT '图片',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`check_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='成活率调查表';

-- ----------------------------
-- 10. forest_growth_measurement 生长量测定
-- ----------------------------
CREATE TABLE `forest_growth_measurement` (
  `measurement_id` bigint NOT NULL AUTO_INCREMENT COMMENT '测定ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `sample_count` int DEFAULT NULL COMMENT '样地数量',
  `avg_height` decimal(10,2) DEFAULT NULL COMMENT '平均树高（m）',
  `avg_dbh` decimal(10,2) DEFAULT NULL COMMENT '平均胸径（cm）',
  `avg_crown_width` decimal(10,2) DEFAULT NULL COMMENT '平均冠幅（m）',
  `height_growth` decimal(10,2) DEFAULT NULL COMMENT '树高年生长量（m）',
  `dbh_growth` decimal(10,2) DEFAULT NULL COMMENT '胸径年生长量（cm）',
  `pest_disease_status` varchar(500) DEFAULT NULL COMMENT '病虫害情况',
  `pest_disease_images` varchar(1000) DEFAULT NULL COMMENT '病虫害照片',
  `weed_status` varchar(500) DEFAULT NULL COMMENT '杂草灌木情况',
  `weed_images` varchar(1000) DEFAULT NULL COMMENT '杂草照片',
  `natural_disaster` varchar(500) DEFAULT NULL COMMENT '自然灾害',
  `surveyor` varchar(50) DEFAULT NULL COMMENT '调查人',
  `survey_date` date DEFAULT NULL COMMENT '调查日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`measurement_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='生长量测定表';

-- ----------------------------
-- 11. forest_canopy_survey 郁闭度调查
-- ----------------------------
CREATE TABLE `forest_canopy_survey` (
  `survey_id` bigint NOT NULL AUTO_INCREMENT COMMENT '调查ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `sample_count` int DEFAULT NULL COMMENT '样地数量',
  `canopy_density` decimal(5,2) DEFAULT NULL COMMENT '郁闭度',
  `canopy_density_level` varchar(10) DEFAULT NULL COMMENT '郁闭度等级（疏/中/密）',
  `understory_vegetation` varchar(200) DEFAULT NULL COMMENT '林下植被情况',
  `natural_regeneration` varchar(200) DEFAULT NULL COMMENT '天然更新情况',
  `stand_structure` varchar(20) DEFAULT NULL COMMENT '林分结构（单层/复层）',
  `surveyor` varchar(50) DEFAULT NULL COMMENT '调查人',
  `survey_date` date DEFAULT NULL COMMENT '调查日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`survey_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='郁闭度调查表';

-- ----------------------------
-- 12. forest_volume_estimation 蓄积量估算
-- ----------------------------
CREATE TABLE `forest_volume_estimation` (
  `estimation_id` bigint NOT NULL AUTO_INCREMENT COMMENT '估算ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `sample_count` int DEFAULT NULL COMMENT '样地数量',
  `avg_height` decimal(10,2) DEFAULT NULL COMMENT '平均树高（m）',
  `avg_dbh` decimal(10,2) DEFAULT NULL COMMENT '平均胸径（cm）',
  `stand_density` int DEFAULT NULL COMMENT '林分密度（株/亩）',
  `volume_per_mu` decimal(10,2) DEFAULT NULL COMMENT '亩蓄积量（m³/亩）',
  `volume_per_hectare` decimal(10,2) DEFAULT NULL COMMENT '公顷蓄积量（m³/ha）',
  `total_volume` decimal(10,2) DEFAULT NULL COMMENT '总蓄积量（m³）',
  `annual_growth` decimal(10,2) DEFAULT NULL COMMENT '年生长量（m³/亩）',
  `growth_rate` decimal(5,2) DEFAULT NULL COMMENT '生长率（%）',
  `natural_disaster_name` varchar(50) DEFAULT NULL COMMENT '自然灾害名称',
  `natural_disaster_area` decimal(10,2) DEFAULT NULL COMMENT '灾害面积（亩）',
  `disease_name` varchar(50) DEFAULT NULL COMMENT '病害名称',
  `disease_area` decimal(10,2) DEFAULT NULL COMMENT '病害面积（亩）',
  `pest_name` varchar(50) DEFAULT NULL COMMENT '虫害名称',
  `pest_area` decimal(10,2) DEFAULT NULL COMMENT '虫害面积（亩）',
  `surveyor` varchar(50) DEFAULT NULL COMMENT '调查人',
  `survey_date` date DEFAULT NULL COMMENT '调查日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `images` varchar(1000) DEFAULT NULL COMMENT '图片',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`estimation_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='蓄积量估算表';

-- ----------------------------
-- 13. forest_harvest_record 采伐记录
-- ----------------------------
CREATE TABLE `forest_harvest_record` (
  `harvest_id` bigint NOT NULL AUTO_INCREMENT COMMENT '采伐ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `harvest_type` varchar(20) DEFAULT NULL COMMENT '采伐类型（主伐/间伐/卫生伐/更新伐）',
  `harvest_method` varchar(20) DEFAULT NULL COMMENT '采伐方式（皆伐/择伐/渐伐）',
  `harvest_area` decimal(10,2) DEFAULT NULL COMMENT '采伐面积（亩）',
  `harvest_start_date` date DEFAULT NULL COMMENT '采伐开始日期',
  `harvest_end_date` date DEFAULT NULL COMMENT '采伐结束日期',
  `harvested_trees` int DEFAULT NULL COMMENT '采伐株数',
  `total_volume` decimal(10,2) DEFAULT NULL COMMENT '采伐蓄积（m³）',
  `timber_output` decimal(10,2) DEFAULT NULL COMMENT '出材量（m³）',
  `output_rate` decimal(5,2) DEFAULT NULL COMMENT '出材率（%）',
  `residue_treatment` varchar(50) DEFAULT NULL COMMENT '采伐剩余物处理',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(50) DEFAULT NULL COMMENT '监管人员',
  `harvest_images` varchar(1000) DEFAULT NULL COMMENT '现场照片',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`harvest_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='采伐记录表';

-- ----------------------------
-- 14. forest_timber_scaling 木材检尺
-- ----------------------------
CREATE TABLE `forest_timber_scaling` (
  `scaling_id` bigint NOT NULL AUTO_INCREMENT COMMENT '检尺ID',
  `harvest_id` bigint DEFAULT NULL COMMENT '采伐记录ID',
  `land_id` bigint NOT NULL COMMENT '林地ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '林地名称',
  `species_name` varchar(50) DEFAULT NULL COMMENT '树种',
  `log_grade` varchar(10) DEFAULT NULL COMMENT '材种等级（一等/二等/三等/等外）',
  `log_length` decimal(10,2) DEFAULT NULL COMMENT '材长（m）',
  `log_diameter` decimal(10,2) DEFAULT NULL COMMENT '检尺径（cm）',
  `log_count` int DEFAULT NULL COMMENT '根数',
  `log_volume` decimal(10,2) DEFAULT NULL COMMENT '单根材积（m³）',
  `total_volume` decimal(10,2) DEFAULT NULL COMMENT '总材积（m³）',
  `usage` varchar(50) DEFAULT NULL COMMENT '用途（锯材/造纸/人造板/薪材）',
  `surveyor` varchar(50) DEFAULT NULL COMMENT '检尺人',
  `survey_date` date DEFAULT NULL COMMENT '检尺日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`scaling_id`),
  KEY `idx_harvest_id` (`harvest_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='木材检尺表';

SET FOREIGN_KEY_CHECKS = 1;