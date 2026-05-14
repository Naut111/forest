-- =============================================
-- 农业表恢复脚本（15张）
-- 从 frog_agriculture_full.sql 提取原始表结构
-- =============================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- =============================================
-- 一、产前准备（4张）
-- =============================================

-- ----------------------------
-- 1. land_tillage 整地
-- ----------------------------
DROP TABLE IF EXISTS `land_tillage`;
CREATE TABLE `land_tillage` (
  `tillage_id` bigint NOT NULL AUTO_INCREMENT COMMENT '整地ID',
  `land_id` bigint NOT NULL COMMENT '地块ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '地块名称',
  `tillage_method` varchar(50) DEFAULT NULL COMMENT '整地方式（翻耕/旋耕/深松）',
  `start_date` date DEFAULT NULL COMMENT '开始日期',
  `end_date` date DEFAULT NULL COMMENT '结束日期',
  `tillage_technique` varchar(50) DEFAULT NULL COMMENT '整地技术（常规/免耕/少耕）',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `tillage_effect` varchar(10) DEFAULT NULL COMMENT '整地效果（优/良/中/差）',
  `tillage_images` varchar(1000) DEFAULT NULL COMMENT '现场照片URL',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`tillage_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='整地表';

-- ----------------------------
-- 2. land_subsoiling 深松
-- ----------------------------
DROP TABLE IF EXISTS `land_subsoiling`;
CREATE TABLE `land_subsoiling` (
  `subsoiling_id` bigint NOT NULL AUTO_INCREMENT COMMENT '深松ID',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID',
  `land_name` varchar(255) DEFAULT NULL COMMENT '地块名称',
  `start_date` date DEFAULT NULL COMMENT '开始日期',
  `end_date` date DEFAULT NULL COMMENT '结束日期',
  `subsoiling_depth` decimal(10,2) DEFAULT NULL COMMENT '深松深度(cm)',
  `is_compact` char(1) DEFAULT '0' COMMENT '是否压实（0否 1是）',
  `operator_name` varchar(100) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(100) DEFAULT NULL COMMENT '监管人员',
  `subsoiling_images` varchar(1000) DEFAULT NULL COMMENT '现场照片URL',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`subsoiling_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_start_date` (`start_date`),
  KEY `idx_end_date` (`end_date`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='深松表';

-- ----------------------------
-- 3. land_sowing 播种
-- ----------------------------
DROP TABLE IF EXISTS `land_sowing`;
CREATE TABLE `land_sowing` (
  `sowing_id` bigint NOT NULL AUTO_INCREMENT COMMENT '播种ID',
  `land_id` bigint NOT NULL COMMENT '地块ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '地块名称',
  `machine_id` bigint DEFAULT NULL COMMENT '机械ID',
  `machine_name` varchar(100) DEFAULT NULL COMMENT '机械名称',
  `sowing_start_date` date DEFAULT NULL COMMENT '播种开始日期',
  `sowing_end_date` date DEFAULT NULL COMMENT '播种结束日期',
  `machine_type` varchar(50) DEFAULT NULL COMMENT '机械类型（播种机/无人机/人工）',
  `machine_number` varchar(50) DEFAULT NULL COMMENT '机械编号',
  `operator_name` varchar(50) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `test_status` varchar(10) DEFAULT NULL COMMENT '试播状态（合格/不合格）',
  `supervisor_name` varchar(50) DEFAULT NULL COMMENT '监管人员',
  `sowing_images` varchar(1000) DEFAULT NULL COMMENT '现场照片URL',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`sowing_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_machine_id` (`machine_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='播种表';

-- ----------------------------
-- 4. land_plant_plan 种植方案
-- ----------------------------
DROP TABLE IF EXISTS `land_plant_plan`;
CREATE TABLE `land_plant_plan` (
  `plan_id` bigint NOT NULL AUTO_INCREMENT COMMENT '方案ID',
  `land_id` bigint NOT NULL COMMENT '地块ID',
  `land_name` varchar(100) DEFAULT NULL COMMENT '地块名称',
  `germplasm_id` bigint DEFAULT NULL COMMENT '种质ID',
  `variety_name` varchar(100) DEFAULT NULL COMMENT '品种名称',
  `plant_mode` varchar(50) DEFAULT NULL COMMENT '种植模式',
  `plant_density` decimal(10,2) DEFAULT NULL COMMENT '种植密度（株/亩）',
  `row_spacing` decimal(10,2) DEFAULT NULL COMMENT '行距（cm）',
  `plant_spacing` decimal(10,2) DEFAULT NULL COMMENT '株距（cm）',
  `sowing_depth` decimal(10,2) DEFAULT NULL COMMENT '播种深度（cm）',
  `drip_depth` decimal(10,2) DEFAULT NULL COMMENT '滴灌深度（cm）',
  `base_fertilizer` decimal(10,2) DEFAULT NULL COMMENT '基肥用量（斤/亩）',
  `oral_fertilizer` decimal(10,2) DEFAULT NULL COMMENT '口肥用量（斤/亩）',
  `plant_images` varchar(1000) DEFAULT NULL COMMENT '方案图片URL',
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
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='种植方案表';

-- =============================================
-- 二、产中作业（3张）
-- =============================================

-- ----------------------------
-- 5. land_tillage_fertilization 整地施肥
-- ----------------------------
DROP TABLE IF EXISTS `land_tillage_fertilization`;
CREATE TABLE `land_tillage_fertilization` (
  `tillage_fertilization_id` bigint NOT NULL AUTO_INCREMENT COMMENT '整地施肥ID',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID',
  `land_name` varchar(255) DEFAULT NULL COMMENT '地块名称',
  `operation_date_start` date DEFAULT NULL COMMENT '作业开始日期',
  `operation_date_end` date DEFAULT NULL COMMENT '作业结束日期',
  `tillage_depth` decimal(5,2) DEFAULT NULL COMMENT '整地深度（cm）',
  `tillage_depth_actual` decimal(5,2) DEFAULT NULL COMMENT '实际整地深度（cm）',
  `fertilization_depth` decimal(5,2) DEFAULT NULL COMMENT '施肥深度（cm）',
  `fertilization_depth_actual` decimal(5,2) DEFAULT NULL COMMENT '实际施肥深度（cm）',
  `fertilizer_amount` decimal(10,2) DEFAULT NULL COMMENT '施肥量',
  `is_compacting` char(1) DEFAULT '0' COMMENT '是否压实（0否 1是）',
  `compacting_images` varchar(1000) DEFAULT NULL COMMENT '压实照片URL',
  `operator_name` varchar(100) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(100) DEFAULT NULL COMMENT '监管人员',
  `tillage_images` varchar(1000) DEFAULT NULL COMMENT '整地照片URL',
  `fertilization_images` varchar(1000) DEFAULT NULL COMMENT '施肥照片URL',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`tillage_fertilization_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_operation_date_start` (`operation_date_start`),
  KEY `idx_operation_date_end` (`operation_date_end`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='整地施肥表';

-- ----------------------------
-- 6. land_weeding 除草
-- ----------------------------
DROP TABLE IF EXISTS `land_weeding`;
CREATE TABLE `land_weeding` (
  `weeding_id` bigint NOT NULL AUTO_INCREMENT COMMENT '除草ID',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID',
  `land_name` varchar(255) DEFAULT NULL COMMENT '地块名称',
  `weeding_type` varchar(20) DEFAULT NULL COMMENT '除草方式（化学/机械/人工）',
  `start_date` date DEFAULT NULL COMMENT '开始日期',
  `end_date` date DEFAULT NULL COMMENT '结束日期',
  `material_id` bigint DEFAULT NULL COMMENT '农资ID',
  `pesticide_name` varchar(255) DEFAULT NULL COMMENT '农药名称',
  `pesticide_amount` decimal(10,2) DEFAULT NULL COMMENT '农药用量',
  `is_dilution` char(1) DEFAULT '0' COMMENT '是否稀释（0否 1是）',
  `spray_tool` varchar(100) DEFAULT NULL COMMENT '喷洒工具',
  `water_amount` decimal(10,2) DEFAULT NULL COMMENT '用水量（升/亩）',
  `operator_name` varchar(100) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `weeding_images` varchar(1000) DEFAULT NULL COMMENT '现场照片URL',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`weeding_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_weeding_type` (`weeding_type`),
  KEY `idx_start_date` (`start_date`),
  KEY `idx_end_date` (`end_date`),
  KEY `idx_company_id` (`company_id`),
  KEY `idx_material_id` (`material_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='除草表';

-- ----------------------------
-- 7. land_aerial_spray 飞防
-- ----------------------------
DROP TABLE IF EXISTS `land_aerial_spray`;
CREATE TABLE `land_aerial_spray` (
  `aerial_spray_id` bigint NOT NULL AUTO_INCREMENT COMMENT '飞防ID',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID',
  `land_name` varchar(255) DEFAULT NULL COMMENT '地块名称',
  `spray_times` int DEFAULT NULL COMMENT '喷洒次数',
  `operation_date_start` date DEFAULT NULL COMMENT '作业开始日期',
  `operation_date_end` date DEFAULT NULL COMMENT '作业结束日期',
  `material_id` bigint DEFAULT NULL COMMENT '农资ID',
  `pesticide_name` varchar(255) DEFAULT NULL COMMENT '农药名称',
  `pesticide_amount` decimal(10,2) DEFAULT NULL COMMENT '农药用量',
  `is_dilution` char(1) DEFAULT '0' COMMENT '是否稀释（0否 1是）',
  `dilution_images` varchar(1000) DEFAULT NULL COMMENT '稀释照片URL',
  `spray_tool` varchar(100) DEFAULT NULL COMMENT '喷洒工具',
  `water_amount` decimal(10,2) DEFAULT NULL COMMENT '用水量（升/亩）',
  `operator_name` varchar(100) DEFAULT NULL COMMENT '作业人员',
  `operator_phone` varchar(20) DEFAULT NULL COMMENT '联系电话',
  `supervisor_name` varchar(100) DEFAULT NULL COMMENT '监管人员',
  `spray_images` varchar(1000) DEFAULT NULL COMMENT '现场照片URL',
  `actual_area` decimal(10,2) DEFAULT NULL COMMENT '实际面积（亩）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`aerial_spray_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_spray_times` (`spray_times`),
  KEY `idx_material_id` (`material_id`),
  KEY `idx_operation_date_start` (`operation_date_start`),
  KEY `idx_operation_date_end` (`operation_date_end`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='飞防表';

-- =============================================
-- 三、生长报告（6张）
-- =============================================

-- ----------------------------
-- 8. crop_growth_report_first 第一次生长报告
-- ----------------------------
DROP TABLE IF EXISTS `crop_growth_report_first`;
CREATE TABLE `crop_growth_report_first` (
  `report_first_id` bigint NOT NULL AUTO_INCREMENT COMMENT '报告ID',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID',
  `land_name` varchar(255) DEFAULT NULL COMMENT '地块名称',
  `group_count` int DEFAULT NULL COMMENT '小组数量',
  `ridge_width` decimal(10,2) DEFAULT NULL COMMENT '垄宽(cm)',
  `weed_control_effect` varchar(20) DEFAULT NULL COMMENT '除草效果（优/良/中/差）',
  `neatness` varchar(20) DEFAULT NULL COMMENT '整齐度（优/良/中/差）',
  `has_pest_disease` char(1) DEFAULT '0' COMMENT '有无病虫害（0无 1有）',
  `surveyor` varchar(100) DEFAULT NULL COMMENT '调查人',
  `survey_date` date DEFAULT NULL COMMENT '调查日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `images` varchar(1000) DEFAULT NULL COMMENT '图片URL',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`report_first_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='第一次生长报告表';

-- ----------------------------
-- 9. crop_growth_report_first_group 第一次生长报告小组
-- ----------------------------
DROP TABLE IF EXISTS `crop_growth_report_first_group`;
CREATE TABLE `crop_growth_report_first_group` (
  `group_id` bigint NOT NULL AUTO_INCREMENT COMMENT '小组ID',
  `report_first_id` bigint DEFAULT NULL COMMENT '报告ID',
  `group_name` varchar(50) DEFAULT NULL COMMENT '小组名称（第1组/第2组/...）',
  `plant_count_left` int DEFAULT NULL COMMENT '左5行株数',
  `plant_count_right` int DEFAULT NULL COMMENT '右5行株数',
  `sort_order` int DEFAULT NULL COMMENT '排序',
  PRIMARY KEY (`group_id`),
  KEY `idx_report_first_id` (`report_first_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='第一次生长报告小组表';

-- ----------------------------
-- 10. crop_growth_report_second 第二次生长报告
-- ----------------------------
DROP TABLE IF EXISTS `crop_growth_report_second`;
CREATE TABLE `crop_growth_report_second` (
  `report_second_id` bigint NOT NULL AUTO_INCREMENT COMMENT '报告ID',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID',
  `land_name` varchar(255) DEFAULT NULL COMMENT '地块名称',
  `pest_disease` varchar(20) DEFAULT NULL COMMENT '病虫害（有/无）',
  `pest_disease_images` varchar(1000) DEFAULT NULL COMMENT '病虫害图片',
  `weed_condition` varchar(20) DEFAULT NULL COMMENT '杂草情况（优/良/中/差）',
  `weed_images` varchar(1000) DEFAULT NULL COMMENT '杂草图片',
  `seedling_growth` varchar(20) DEFAULT NULL COMMENT '幼苗长势（优/良/中/差）',
  `seedling_images` varchar(1000) DEFAULT NULL COMMENT '幼苗图片',
  `fertilizer_effect` varchar(20) DEFAULT NULL COMMENT '肥效（优/良/中/差）',
  `fertilizer_images` varchar(1000) DEFAULT NULL COMMENT '肥效图片',
  `natural_disaster` varchar(200) DEFAULT NULL COMMENT '自然灾害',
  `yield_estimate` varchar(20) DEFAULT NULL COMMENT '产量预估（高/中/低）',
  `yield_reduce_percent` decimal(5,2) DEFAULT NULL COMMENT '减产比例(%)',
  `surveyor` varchar(100) DEFAULT NULL COMMENT '调查人',
  `survey_date` date DEFAULT NULL COMMENT '调查日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`report_second_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='第二次生长报告表';

-- ----------------------------
-- 11. crop_growth_report_third 第三次生长报告
-- ----------------------------
DROP TABLE IF EXISTS `crop_growth_report_third`;
CREATE TABLE `crop_growth_report_third` (
  `report_third_id` bigint NOT NULL AUTO_INCREMENT COMMENT '报告ID',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID',
  `land_name` varchar(255) DEFAULT NULL COMMENT '地块名称',
  `zone_count` int DEFAULT NULL COMMENT '样区数量',
  `yield_estimate` varchar(20) DEFAULT NULL COMMENT '产量预估（高/中/低）',
  `yield_reduce_percent` decimal(5,2) DEFAULT NULL COMMENT '减产比例(%)',
  `surveyor` varchar(100) DEFAULT NULL COMMENT '调查人',
  `survey_date` date DEFAULT NULL COMMENT '调查日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`report_third_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='第三次生长报告表';

-- ----------------------------
-- 12. crop_growth_report_third_zone 第三次生长报告样区
-- ----------------------------
DROP TABLE IF EXISTS `crop_growth_report_third_zone`;
CREATE TABLE `crop_growth_report_third_zone` (
  `zone_id` bigint NOT NULL AUTO_INCREMENT COMMENT '样区ID',
  `report_third_id` bigint DEFAULT NULL COMMENT '报告ID',
  `zone_name` varchar(50) DEFAULT NULL COMMENT '样区名称（第1区/第2区/...）',
  `total_plants` int DEFAULT NULL COMMENT '总株数',
  `empty_stalks` int DEFAULT NULL COMMENT '空秆数',
  `natural_disaster` varchar(200) DEFAULT NULL COMMENT '自然灾害',
  `pest_disease` varchar(200) DEFAULT NULL COMMENT '病虫害',
  `fertilizer_effect` varchar(20) DEFAULT NULL COMMENT '肥效（优/良/中/差）',
  `sort_order` int DEFAULT NULL COMMENT '排序',
  PRIMARY KEY (`zone_id`),
  KEY `idx_report_third_id` (`report_third_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='第三次生长报告样区表';

-- ----------------------------
-- 13. crop_growth_report_fourth 第四次生长报告
-- ----------------------------
DROP TABLE IF EXISTS `crop_growth_report_fourth`;
CREATE TABLE `crop_growth_report_fourth` (
  `report_fourth_id` bigint NOT NULL AUTO_INCREMENT COMMENT '报告ID',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID',
  `land_name` varchar(255) DEFAULT NULL COMMENT '地块名称',
  `maturity` varchar(50) DEFAULT NULL COMMENT '成熟度（1/3乳熟/1/2蜡熟/完熟）',
  `natural_disaster_name` varchar(200) DEFAULT NULL COMMENT '自然灾害名称',
  `natural_disaster_area` decimal(10,2) DEFAULT NULL COMMENT '受灾面积(亩)',
  `disease_name` varchar(200) DEFAULT NULL COMMENT '病害名称',
  `disease_area` decimal(10,2) DEFAULT NULL COMMENT '病害面积(亩)',
  `pest_name` varchar(200) DEFAULT NULL COMMENT '虫害名称',
  `pest_area` decimal(10,2) DEFAULT NULL COMMENT '虫害面积(亩)',
  `yield_estimate` varchar(20) DEFAULT NULL COMMENT '产量预估（高/中/低）',
  `yield_reduce_percent` decimal(5,2) DEFAULT NULL COMMENT '减产比例(%)',
  `surveyor` varchar(100) DEFAULT NULL COMMENT '调查人',
  `survey_date` date DEFAULT NULL COMMENT '调查日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `images` varchar(1000) DEFAULT NULL COMMENT '图片',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`report_fourth_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='第四次生长报告表';

-- =============================================
-- 四、产后记录（2张）
-- =============================================

-- ----------------------------
-- 14. crop_yield_record 产量记录
-- ----------------------------
DROP TABLE IF EXISTS `crop_yield_record`;
CREATE TABLE `crop_yield_record` (
  `yield_record_id` bigint NOT NULL AUTO_INCREMENT COMMENT '产量记录ID',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID',
  `land_name` varchar(255) DEFAULT NULL COMMENT '地块名称',
  `zone_count` int DEFAULT NULL COMMENT '样区数量',
  `yield_per_mu` decimal(10,2) DEFAULT NULL COMMENT '亩产(斤/亩)',
  `yield_per_hectare` decimal(10,2) DEFAULT NULL COMMENT '公顷产量(公斤/公顷)',
  `grains_per_ear` int DEFAULT NULL COMMENT '穗粒数',
  `hundred_grain_weight` decimal(10,2) DEFAULT NULL COMMENT '百粒重(g)',
  `effective_ears_per_mu` int DEFAULT NULL COMMENT '有效穗数/亩',
  `moisture_content` decimal(5,2) DEFAULT NULL COMMENT '含水量(%)',
  `surveyor` varchar(100) DEFAULT NULL COMMENT '调查人',
  `survey_date` date DEFAULT NULL COMMENT '调查日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '公司ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0存在 2删除）',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`yield_record_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='产量记录表';

-- ----------------------------
-- 15. crop_yield_record_zone 产量记录样区
-- ----------------------------
DROP TABLE IF EXISTS `crop_yield_record_zone`;
CREATE TABLE `crop_yield_record_zone` (
  `zone_id` bigint NOT NULL AUTO_INCREMENT COMMENT '样区ID',
  `yield_record_id` bigint DEFAULT NULL COMMENT '产量记录ID',
  `zone_name` varchar(50) DEFAULT NULL COMMENT '样区名称（第1区/第2区/...）',
  `effective_ears` int DEFAULT NULL COMMENT '有效穗数',
  `sort_order` int DEFAULT NULL COMMENT '排序',
  PRIMARY KEY (`zone_id`),
  KEY `idx_yield_record_id` (`yield_record_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='产量记录样区表';

SET FOREIGN_KEY_CHECKS = 1;