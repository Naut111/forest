-- MySQL dump 10.13  Distrib 8.0.45, for Linux (x86_64)
--
-- Host: localhost    Database: frog_agriculture_os
-- ------------------------------------------------------
-- Server version	8.0.45

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `agriculture_baseinfo`
--

DROP TABLE IF EXISTS `agriculture_baseinfo`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_baseinfo` (
  `base_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鍩哄湴ID',
  `base_short_name` varchar(20) NOT NULL DEFAULT '' COMMENT '鍩哄湴绠€绉?,
  `base_code` varchar(20) NOT NULL DEFAULT '' COMMENT '鍩哄湴缂栧彿',
  `base_name` varchar(30) NOT NULL DEFAULT '' COMMENT '鍩哄湴鍏ㄧО',
  `base_leader` varchar(10) NOT NULL DEFAULT '' COMMENT '鍩哄湴璐熻矗浜?,
  `leader_tel` varchar(17) NOT NULL DEFAULT '' COMMENT '鍩哄湴璐熻矗浜虹數璇?,
  `base_address` varchar(500) NOT NULL DEFAULT '' COMMENT '鍩哄湴璐熻矗浜哄湴鍧€',
  `base_area` varchar(30) NOT NULL DEFAULT '' COMMENT '鍩哄湴闈㈢Н',
  `base_altitude` int NOT NULL DEFAULT '0' COMMENT '鍩哄湴娴锋嫈',
  `base_img` varchar(500) NOT NULL DEFAULT '' COMMENT '鐜板満鍥剧墖',
  `base_des` varchar(1000) NOT NULL DEFAULT '' COMMENT '鍩哄湴鎻忚堪',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `base_coordinate` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`base_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb3 COMMENT='鍩哄湴淇℃伅琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_batch_task`
--

DROP TABLE IF EXISTS `agriculture_batch_task`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_batch_task` (
  `task_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '浠诲姟ID',
  `batch_id` bigint unsigned DEFAULT NULL COMMENT '鎵规ID',
  `task_head` bigint unsigned DEFAULT NULL COMMENT '浠诲姟璐熻矗浜?,
  `task_name` varchar(50) NOT NULL DEFAULT '' COMMENT '浠诲姟鍚嶇О',
  `plan_start` datetime DEFAULT NULL COMMENT '璁″垝寮€濮嬫棩鏈?,
  `plan_finish` datetime DEFAULT NULL COMMENT '璁″垝缁撴潫鏃ユ湡',
  `actual_start` datetime DEFAULT NULL COMMENT '瀹為檯寮€濮嬫棩鏈?,
  `actual_finish` datetime DEFAULT NULL COMMENT '瀹為檯缁撴潫鏃ユ湡',
  `task_detail` varchar(2000) NOT NULL DEFAULT '' COMMENT '浠诲姟璇︽儏',
  `task_images` text COMMENT '鍥剧墖璧勬枡',
  `task_videos` text COMMENT '瑙嗛璧勬枡',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`task_id`)
) ENGINE=InnoDB AUTO_INCREMENT=90 DEFAULT CHARSET=utf8mb3 COMMENT='鎵规浠诲姟琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_cost_employee`
--

DROP TABLE IF EXISTS `agriculture_cost_employee`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_cost_employee` (
  `cost_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT 'ID',
  `task_id` bigint NOT NULL DEFAULT '0' COMMENT '浠诲姟ID',
  `employee_id` bigint NOT NULL DEFAULT '0' COMMENT '闆囧憳ID',
  `working_hours` decimal(8,2) NOT NULL DEFAULT '0.00' COMMENT '宸ユ椂',
  `working_start` datetime DEFAULT NULL COMMENT '寮€濮嬫棩鏈?,
  `working_finish` datetime DEFAULT NULL COMMENT '缁撴潫鏃ユ湡',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`cost_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb3 COMMENT='浜哄伐宸ユ椂琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_cost_machine`
--

DROP TABLE IF EXISTS `agriculture_cost_machine`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_cost_machine` (
  `cost_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT 'ID',
  `task_id` bigint NOT NULL DEFAULT '0' COMMENT '浠诲姟ID',
  `machine_id` bigint NOT NULL DEFAULT '0' COMMENT '鏈烘ID',
  `machine_count` int NOT NULL DEFAULT '0' COMMENT '鏈烘鏁伴噺',
  `working_hours` decimal(8,2) NOT NULL DEFAULT '0.00' COMMENT '宸ユ椂',
  `working_start` datetime DEFAULT NULL COMMENT '寮€濮嬫棩鏈?,
  `working_finish` datetime DEFAULT NULL COMMENT '缁撴潫鏃ユ湡',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`cost_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb3 COMMENT='鏈烘宸ユ椂琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_cost_material`
--

DROP TABLE IF EXISTS `agriculture_cost_material`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_cost_material` (
  `cost_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT 'ID',
  `task_id` bigint NOT NULL DEFAULT '0' COMMENT '浠诲姟ID',
  `material_id` bigint NOT NULL DEFAULT '0' COMMENT '鍐滆祫ID',
  `material_count` int NOT NULL DEFAULT '0' COMMENT '浣跨敤鏁伴噺',
  `measure_unit` varchar(10) NOT NULL DEFAULT '' COMMENT '璁￠噺鍗曚綅',
  `working_start` datetime DEFAULT NULL COMMENT '寮€濮嬫棩鏈?,
  `working_finish` datetime DEFAULT NULL COMMENT '缁撴潫鏃ユ湡',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`cost_id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb3 COMMENT='鍐滆祫鐢ㄩ噺琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_crop_batch`
--

DROP TABLE IF EXISTS `agriculture_crop_batch`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_crop_batch` (
  `batch_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鎵规ID',
  `batch_name` varchar(50) NOT NULL COMMENT '鎵规鍚嶇О',
  `germplasm_id` bigint NOT NULL COMMENT '绉嶈川ID',
  `land_id` bigint NOT NULL DEFAULT '0' COMMENT '鍦板潡ID',
  `crop_area` decimal(10,2) NOT NULL DEFAULT '0.00' COMMENT '绉嶆闈㈢Н锛堜憨锛?,
  `start_time` datetime DEFAULT NULL COMMENT '寮€濮嬫椂闂?,
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `batch_head` bigint NOT NULL DEFAULT '0' COMMENT '璐熻矗浜篒d',
  PRIMARY KEY (`batch_id`)
) ENGINE=InnoDB AUTO_INCREMENT=43 DEFAULT CHARSET=utf8mb3 COMMENT='浣滅墿鎵规琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_employee`
--

DROP TABLE IF EXISTS `agriculture_employee`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_employee` (
  `employee_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '闆囧憳ID',
  `employee_code` varchar(20) NOT NULL DEFAULT '' COMMENT '缂栫爜',
  `employee_name` varchar(10) NOT NULL DEFAULT '' COMMENT '濮撳悕',
  `employee_type` char(1) NOT NULL DEFAULT '0' COMMENT '瀛楀吀 agriculture_employee_type',
  `employee_tel` varchar(20) NOT NULL DEFAULT '' COMMENT '鎵嬫満鍙风爜',
  `employee_sex` char(1) NOT NULL DEFAULT '0' COMMENT '瀛楀吀 sys_user_sex',
  `employee_address` varchar(200) NOT NULL DEFAULT '' COMMENT '鍦板潃',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT 'ID',
  PRIMARY KEY (`employee_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb3 COMMENT='闆囧憳琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_germplasm`
--

DROP TABLE IF EXISTS `agriculture_germplasm`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_germplasm` (
  `germplasm_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '绉嶈川ID',
  `crop_name` varchar(50) NOT NULL DEFAULT '' COMMENT '浣滅墿鍚嶇О',
  `crop_en_name` varchar(50) NOT NULL DEFAULT '' COMMENT '浣滅墿鑻辨枃鍚嶇О',
  `germplasm_name` varchar(50) NOT NULL DEFAULT '' COMMENT '绉嶈川鍚嶇О',
  `germplasm_en_name` varchar(50) NOT NULL DEFAULT '' COMMENT '绉嶈川鑻辨枃鍚嶇О',
  `germplasm_img` varchar(100) NOT NULL DEFAULT '' COMMENT '绉嶈川鍥剧墖',
  `germplasm_des` varchar(500) NOT NULL DEFAULT '' COMMENT '瀹ｄ紶璇?,
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`germplasm_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb3 COMMENT='绉嶈川琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_germplasm_intro`
--

DROP TABLE IF EXISTS `agriculture_germplasm_intro`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_germplasm_intro` (
  `intro_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '浠嬬粛ID',
  `germplasm_id` bigint NOT NULL COMMENT '绉嶈川ID',
  `intro_name` varchar(50) NOT NULL DEFAULT '' COMMENT '鍚嶇О',
  `intro_img` varchar(100) NOT NULL DEFAULT '' COMMENT '鍥剧墖',
  `intro_des` varchar(1000) NOT NULL DEFAULT '' COMMENT '鎻忚堪',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`intro_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb3 COMMENT='绉嶈川浠嬬粛琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_land`
--

DROP TABLE IF EXISTS `agriculture_land`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_land` (
  `land_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鍦板潡ID',
  `land_name` varchar(50) NOT NULL DEFAULT '' COMMENT '鍦板潡鍚嶇О',
  `land_type` char(1) NOT NULL DEFAULT '0' COMMENT '瀛楀吀 agriculture_land_type',
  `land_area` decimal(10,2) NOT NULL DEFAULT '0.00' COMMENT '鍦板潡闈㈢Н',
  `stroke_weight` tinyint NOT NULL DEFAULT '0' COMMENT '杈规瀹藉害',
  `stroke_color` varchar(50) NOT NULL DEFAULT '' COMMENT '杈规棰滆壊',
  `stroke_opacity` decimal(10,2) NOT NULL DEFAULT '0.00' COMMENT '杈规閫忔槑搴?,
  `land_path` varchar(1000) NOT NULL DEFAULT '' COMMENT '鍦板潡璺緞',
  `fill_color` varchar(50) NOT NULL DEFAULT '' COMMENT '鍦板潡鑳屾櫙棰滆壊',
  `fill_opacity` decimal(10,2) NOT NULL DEFAULT '0.00' COMMENT '鍦板潡閫忔槑搴?,
  `current_batch` bigint NOT NULL DEFAULT '0' COMMENT '褰撳墠绉嶆鎵规',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT 'ID',
  PRIMARY KEY (`land_id`)
) ENGINE=InnoDB AUTO_INCREMENT=36 DEFAULT CHARSET=utf8mb3 COMMENT='鍦板潡琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_machine_info`
--

DROP TABLE IF EXISTS `agriculture_machine_info`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_machine_info` (
  `machine_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鏈烘ID',
  `machine_code` varchar(20) NOT NULL DEFAULT '' COMMENT '鏈烘缂栫爜',
  `machine_name` varchar(50) NOT NULL DEFAULT '' COMMENT '鏈烘鍚嶇О',
  `machine_type_id` bigint NOT NULL DEFAULT '0' COMMENT '鏈烘绫诲埆',
  `measure_unit` varchar(10) NOT NULL DEFAULT '' COMMENT '璁￠噺鍗曚綅',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT 'ID',
  PRIMARY KEY (`machine_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb3 COMMENT='鏈烘淇℃伅琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_machine_type`
--

DROP TABLE IF EXISTS `agriculture_machine_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_machine_type` (
  `machine_type_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鏈烘绫诲埆ID',
  `machine_type_name` varchar(50) NOT NULL DEFAULT '' COMMENT '鏈烘绫诲埆鍚嶇О',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT 'ID',
  PRIMARY KEY (`machine_type_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb3 COMMENT='鏈烘绫诲埆琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_material_info`
--

DROP TABLE IF EXISTS `agriculture_material_info`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_material_info` (
  `material_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鍐滆祫ID',
  `material_code` varchar(20) NOT NULL DEFAULT '' COMMENT '鍐滆祫缂栫爜',
  `material_name` varchar(50) NOT NULL DEFAULT '' COMMENT '鍐滆祫鍚嶇О',
  `material_type_id` bigint NOT NULL DEFAULT '0' COMMENT '鍐滆祫绫诲埆',
  `measure_unit` varchar(10) NOT NULL DEFAULT '' COMMENT '璁￠噺鍗曚綅',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`material_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb3 COMMENT='鍐滆祫淇℃伅琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_material_type`
--

DROP TABLE IF EXISTS `agriculture_material_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_material_type` (
  `material_type_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鍐滆祫绫诲埆ID',
  `material_type_name` varchar(50) NOT NULL DEFAULT '' COMMENT '鍐滆祫绫诲埆鍚嶇О',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`material_type_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb3 COMMENT='鍐滆祫绫诲埆琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_plant_method`
--

DROP TABLE IF EXISTS `agriculture_plant_method`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_plant_method` (
  `method_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鏂规硶ID',
  `germplasm_id` bigint NOT NULL COMMENT '绉嶈川ID',
  `method_name` varchar(50) NOT NULL DEFAULT '' COMMENT '鍚嶇О',
  `method_img` varchar(100) NOT NULL DEFAULT '' COMMENT '鍥剧墖',
  `method_des` varchar(1000) NOT NULL DEFAULT '' COMMENT '鎻忚堪',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`method_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb3 COMMENT='绉嶆鏂规硶琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_standard_job`
--

DROP TABLE IF EXISTS `agriculture_standard_job`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_standard_job` (
  `job_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '浣滀笟浠诲姟ID',
  `germplasm_id` bigint NOT NULL DEFAULT '0' COMMENT '绉嶈川ID',
  `job_name` varchar(50) NOT NULL DEFAULT '' COMMENT '浣滀笟浠诲姟鍚嶇О',
  `cycle_unit` char(1) NOT NULL DEFAULT '0' COMMENT '浣滀笟鍛ㄦ湡鍗曚綅锛?浠ｈ〃鍛?1浠ｈ〃澶╋級',
  `job_start` int NOT NULL DEFAULT '0' COMMENT '璧峰鍛?澶?,
  `job_finish` int NOT NULL DEFAULT '0' COMMENT '缁撴潫鍛?澶?,
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`job_id`)
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb3 COMMENT='鏍囧噯浣滀笟浠诲姟琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_task_employee`
--

DROP TABLE IF EXISTS `agriculture_task_employee`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_task_employee` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT 'ID',
  `task_id` bigint NOT NULL DEFAULT '0' COMMENT '浠诲姟ID',
  `employee_id` bigint NOT NULL DEFAULT '0' COMMENT '闆囧憳ID',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=34 DEFAULT CHARSET=utf8mb3 COMMENT='鎵规浠诲姟宸ヤ汉琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_task_log`
--

DROP TABLE IF EXISTS `agriculture_task_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_task_log` (
  `log_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鏃ュ織ID',
  `task_id` bigint NOT NULL DEFAULT '0' COMMENT '浠诲姟ID',
  `oper_name` varchar(50) NOT NULL DEFAULT '' COMMENT '鎿嶄綔浜哄悕绉?,
  `oper_id` bigint NOT NULL DEFAULT '0' COMMENT '鎿嶄綔浜篒d',
  `oper_des` varchar(500) NOT NULL DEFAULT '' COMMENT '鎿嶄綔鎻忚堪',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`log_id`)
) ENGINE=InnoDB AUTO_INCREMENT=58 DEFAULT CHARSET=utf8mb3 COMMENT='鎵规浠诲姟鏃ュ織琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_trace_code`
--

DROP TABLE IF EXISTS `agriculture_trace_code`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_trace_code` (
  `code_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '婧簮鐮両D',
  `sellpro_id` bigint unsigned NOT NULL DEFAULT '0' COMMENT '浜у搧ID',
  `version_id` bigint unsigned NOT NULL DEFAULT '0' COMMENT '婧簮鐗堟湰ID',
  `trace_code` varchar(500) NOT NULL DEFAULT '' COMMENT '婧簮鐮?,
  `trace_url` varchar(500) NOT NULL DEFAULT '' COMMENT '婧簮閾炬帴',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '2' COMMENT '鐘舵€?1鍙敤 2涓嶅彲鐢?trace_status',
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`code_id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb3 COMMENT='婧簮鐮佽〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_trace_record`
--

DROP TABLE IF EXISTS `agriculture_trace_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_trace_record` (
  `record_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '璁板綍ID',
  `sellpro_id` bigint unsigned NOT NULL DEFAULT '0' COMMENT '浜у搧ID',
  `trace_code` varchar(500) NOT NULL DEFAULT '' COMMENT '婧簮鐮?,
  `query_date` datetime DEFAULT NULL COMMENT '鏌ヨ鏃堕棿',
  `query_address` varchar(50) NOT NULL DEFAULT '' COMMENT '鏌ヨ鍦扮偣',
  `query_coordinate` varchar(50) NOT NULL DEFAULT '' COMMENT '鏌ヨ鍧愭爣',
  `query_city` varchar(50) NOT NULL DEFAULT '' COMMENT '鏌ヨ鍩庡競',
  `city_code` varchar(50) NOT NULL DEFAULT '' COMMENT '鍩庡競浠ｇ爜',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '2' COMMENT '鐘舵€?,
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`record_id`)
) ENGINE=InnoDB AUTO_INCREMENT=98 DEFAULT CHARSET=utf8mb3 COMMENT='婧簮鐮佹煡璇㈣褰曡〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_trace_sellpro`
--

DROP TABLE IF EXISTS `agriculture_trace_sellpro`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_trace_sellpro` (
  `sellpro_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '浜у搧ID',
  `sellpro_name` varchar(20) NOT NULL DEFAULT '' COMMENT '浜у搧鍚嶇О',
  `sellpro_area` varchar(20) NOT NULL DEFAULT '' COMMENT '浜у湴',
  `sellpro_weight` varchar(20) NOT NULL DEFAULT '' COMMENT '浜у搧閲嶉噺',
  `sellpro_guige` varchar(20) NOT NULL DEFAULT '' COMMENT '浜у搧瑙勬牸',
  `sellpro_img` varchar(500) NOT NULL DEFAULT '' COMMENT '浜у搧鍥剧墖',
  `germplasm_id` varchar(100) NOT NULL DEFAULT '' COMMENT '绉嶈川ID',
  `batch_id` varchar(100) NOT NULL DEFAULT '' COMMENT '鎵规ID',
  `land_id` varchar(100) NOT NULL DEFAULT '' COMMENT '鍦板潡ID',
  `device_id` varchar(100) NOT NULL DEFAULT '' COMMENT '鐜璁惧ID',
  `camera_id` varchar(100) NOT NULL DEFAULT '' COMMENT '鐩戞帶璁惧ID',
  `staff_id` varchar(100) NOT NULL DEFAULT '' COMMENT '婧簮浜哄憳ID',
  `shop_id` varchar(100) NOT NULL DEFAULT '' COMMENT '搴楅摵ID',
  `h5_url` varchar(500) NOT NULL DEFAULT '' COMMENT '婧簮椤甸潰',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '2' COMMENT '鐘舵€?1鍙敤 2涓嶅彲鐢?trace_status',
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`sellpro_id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb3 COMMENT='婧簮浜у搧琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_trace_shop`
--

DROP TABLE IF EXISTS `agriculture_trace_shop`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_trace_shop` (
  `shop_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '搴楅摵ID',
  `shop_name` varchar(50) NOT NULL DEFAULT '' COMMENT '搴楅摵鍚嶇О',
  `shop_type` varchar(20) NOT NULL DEFAULT '0' COMMENT '搴楅摵绫诲瀷 1绾夸笂 2绾夸笅',
  `shop_img` varchar(250) NOT NULL DEFAULT '' COMMENT '搴楅摵鍥剧墖',
  `shop_address` varchar(50) NOT NULL DEFAULT '' COMMENT '搴楅摵鍦板潃',
  `shop_coordinate` varchar(50) NOT NULL DEFAULT '' COMMENT '搴楅摵鍧愭爣',
  `shop_contacts` varchar(20) NOT NULL DEFAULT '' COMMENT '搴楅摵鑱旂郴浜?,
  `shop_tel` varchar(20) NOT NULL DEFAULT '' COMMENT '搴楅摵鑱旂郴鏂瑰紡',
  `shop_url` varchar(2000) NOT NULL DEFAULT '' COMMENT '搴楅摵閾炬帴',
  `shop_des` varchar(100) NOT NULL DEFAULT '' COMMENT '搴楅摵鎻忚堪',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '2' COMMENT '鐘舵€?1鍙敤 2涓嶅彲鐢?trace_status',
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`shop_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb3 COMMENT='搴楅摵琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_trace_staff`
--

DROP TABLE IF EXISTS `agriculture_trace_staff`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_trace_staff` (
  `staff_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '鍛樺伐ID',
  `staff_position` varchar(50) NOT NULL DEFAULT '' COMMENT '鍛樺伐鑱屼綅',
  `staff_name` varchar(50) NOT NULL DEFAULT '' COMMENT '鍛樺伐鍚嶇О',
  `staff_tel` varchar(20) NOT NULL DEFAULT '' COMMENT '鍛樺伐鑱旂郴鏂瑰紡',
  `staff_des` varchar(100) NOT NULL DEFAULT '' COMMENT '鍛樺伐鎻忚堪',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '2' COMMENT '鐘舵€?1鍙敤 2涓嶅彲鐢?trace_status',
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`staff_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb3 COMMENT='婧簮浜哄憳琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `agriculture_trace_version`
--

DROP TABLE IF EXISTS `agriculture_trace_version`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agriculture_trace_version` (
  `version_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '婧簮鐗堟湰ID',
  `sellpro_id` bigint unsigned NOT NULL DEFAULT '0' COMMENT '浜у搧ID',
  `version_code` varchar(30) NOT NULL DEFAULT '' COMMENT '婧簮鐗堟湰缂栧彿',
  `expire_date` datetime DEFAULT NULL COMMENT '杩囨湡鏃堕棿',
  `remark` varchar(2000) NOT NULL DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) NOT NULL DEFAULT '2' COMMENT '鐘舵€?1鍙敤 2涓嶅彲鐢?trace_status',
  `order_num` int NOT NULL DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` bigint NOT NULL DEFAULT '0' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` bigint DEFAULT '0' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  PRIMARY KEY (`version_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb3 COMMENT='婧簮鐗堟湰琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `biz_credential`
--

DROP TABLE IF EXISTS `biz_credential`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `biz_credential` (
  `credential_id` bigint NOT NULL AUTO_INCREMENT COMMENT '氓鈥÷両D',
  `project_id` bigint DEFAULT NULL COMMENT '茅隆鹿莽鈥郝甀D',
  `credential_type` varchar(50) DEFAULT '' COMMENT '氓鈥÷伱甭幻ヅ锯€?,
  `credential_subtype` varchar(50) DEFAULT '' COMMENT '氓鈥÷伱ヂ惷甭幻ヅ锯€?,
  `title` varchar(200) DEFAULT '' COMMENT '氓鈥÷伱β犫€∶┞⑺?,
  `description` varchar(500) DEFAULT '' COMMENT '氓鈥÷伱β徛徝柯?,
  `related_entity_type` varchar(50) DEFAULT '' COMMENT '氓鈥β趁佲€澝ヂ久ぢ解€溍甭幻ヅ锯€?,
  `related_entity_id` bigint DEFAULT NULL COMMENT '氓鈥β趁佲€澝ヂ久ぢ解€淚D',
  `credential_date` datetime DEFAULT NULL COMMENT '氓鈥÷伱︹€斅ッε撆?,
  `amount` decimal(18,2) DEFAULT NULL COMMENT '茅鈥♀€樏┞⒙?忙鈥⒙懊┾€÷?,
  `counterparty` varchar(100) DEFAULT '' COMMENT '盲潞陇忙藴鈥溍ヂ姑︹€扳€?,
  `digital_hash` varchar(100) DEFAULT '' COMMENT '忙鈥⒙懊ヂ€斆︹€標溍β?氓鈥溗喢ヂ概?,
  `prev_hash` varchar(100) DEFAULT '' COMMENT '盲赂艩盲赂鈧ヂ濃€斆モ€溗喢ヂ概?,
  `signed_at` datetime DEFAULT NULL COMMENT '莽颅戮氓聬聧忙鈥斅睹┾€斅?,
  `verification_status` char(1) DEFAULT '0' COMMENT '茅陋艗猫炉聛莽艩露忙鈧伱妓?氓戮鈥γ┞捗?1氓路虏茅陋艗猫炉聛 2氓陇卤猫麓楼茂录鈥?,
  `verified_by` varchar(64) DEFAULT '' COMMENT '茅陋艗猫炉聛盲潞潞',
  `verified_at` datetime DEFAULT NULL COMMENT '茅陋艗猫炉聛忙鈥斅睹┾€斅?,
  `status` char(1) DEFAULT '0' COMMENT '莽艩露忙鈧伱妓?忙颅拢氓赂赂 1氓聛艙莽鈥澛尖€?,
  `del_flag` char(1) DEFAULT '0' COMMENT '氓藛聽茅鈩⒙っβ犫€∶ヂ库€?,
  `create_by` varchar(64) DEFAULT '' COMMENT '氓藛鈥好ヂ宦好ㄢ偓鈥?,
  `create_time` datetime DEFAULT NULL COMMENT '氓藛鈥好ヂ宦好︹€斅睹┾€斅?,
  `update_by` varchar(64) DEFAULT '' COMMENT '忙鈥郝疵︹€撀懊ㄢ偓鈥?,
  `update_time` datetime DEFAULT NULL COMMENT '忙鈥郝疵︹€撀懊︹€斅睹┾€斅?,
  `remark` varchar(500) DEFAULT NULL COMMENT '氓陇鈥∶β陈?,
  `company_id` bigint DEFAULT NULL COMMENT '氓鈥βヂ徛窱D',
  PRIMARY KEY (`credential_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='盲赂拧氓艩隆氓鈥÷伱÷?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `crop_growth_report_first`
--

DROP TABLE IF EXISTS `crop_growth_report_first`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `crop_growth_report_first` (
  `report_first_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint DEFAULT NULL COMMENT ' ID',
  `land_name` varchar(255) DEFAULT NULL,
  `group_count` int DEFAULT NULL,
  `ridge_width` decimal(10,2) DEFAULT NULL COMMENT ' (cm)',
  `weed_control_effect` varchar(20) DEFAULT NULL COMMENT '//',
  `neatness` varchar(20) DEFAULT NULL COMMENT '//',
  `has_pest_disease` char(1) DEFAULT '0' COMMENT '0  1 ',
  `surveyor` varchar(100) DEFAULT NULL,
  `survey_date` date DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '0  2 ',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`report_first_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `crop_growth_report_first_group`
--

DROP TABLE IF EXISTS `crop_growth_report_first_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `crop_growth_report_first_group` (
  `group_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `report_first_id` bigint DEFAULT NULL COMMENT ' ID',
  `group_name` varchar(50) DEFAULT NULL COMMENT '/...',
  `plant_count_left` int DEFAULT NULL COMMENT '5 ',
  `plant_count_right` int DEFAULT NULL COMMENT '5 ',
  `sort_order` int DEFAULT NULL,
  PRIMARY KEY (`group_id`),
  KEY `idx_report_first_id` (`report_first_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `crop_growth_report_fourth`
--

DROP TABLE IF EXISTS `crop_growth_report_fourth`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `crop_growth_report_fourth` (
  `report_fourth_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint DEFAULT NULL COMMENT ' ID',
  `land_name` varchar(255) DEFAULT NULL,
  `maturity` varchar(50) DEFAULT NULL COMMENT ' 1/3 / 1/2 /',
  `natural_disaster_name` varchar(200) DEFAULT NULL,
  `natural_disaster_area` decimal(10,2) DEFAULT NULL COMMENT ' ()',
  `disease_name` varchar(200) DEFAULT NULL,
  `disease_area` decimal(10,2) DEFAULT NULL COMMENT ' ()',
  `pest_name` varchar(200) DEFAULT NULL,
  `pest_area` decimal(10,2) DEFAULT NULL COMMENT ' ()',
  `yield_estimate` varchar(20) DEFAULT NULL COMMENT '/',
  `yield_reduce_percent` decimal(5,2) DEFAULT NULL COMMENT ' (%)',
  `surveyor` varchar(100) DEFAULT NULL,
  `survey_date` date DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `images` varchar(1000) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '0  2 ',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`report_fourth_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `crop_growth_report_second`
--

DROP TABLE IF EXISTS `crop_growth_report_second`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `crop_growth_report_second` (
  `report_second_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint DEFAULT NULL COMMENT ' ID',
  `land_name` varchar(255) DEFAULT NULL,
  `pest_disease` varchar(20) DEFAULT NULL COMMENT '/',
  `pest_disease_images` varchar(1000) DEFAULT NULL,
  `weed_condition` varchar(20) DEFAULT NULL COMMENT '//',
  `weed_images` varchar(1000) DEFAULT NULL,
  `seedling_growth` varchar(20) DEFAULT NULL COMMENT '//',
  `seedling_images` varchar(1000) DEFAULT NULL,
  `fertilizer_effect` varchar(20) DEFAULT NULL COMMENT '//',
  `fertilizer_images` varchar(1000) DEFAULT NULL,
  `natural_disaster` varchar(200) DEFAULT NULL,
  `yield_estimate` varchar(20) DEFAULT NULL COMMENT '/',
  `yield_reduce_percent` decimal(5,2) DEFAULT NULL COMMENT ' (%)',
  `surveyor` varchar(100) DEFAULT NULL,
  `survey_date` date DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '0  2 ',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`report_second_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `crop_growth_report_third`
--

DROP TABLE IF EXISTS `crop_growth_report_third`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `crop_growth_report_third` (
  `report_third_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint DEFAULT NULL COMMENT ' ID',
  `land_name` varchar(255) DEFAULT NULL,
  `zone_count` int DEFAULT NULL,
  `yield_estimate` varchar(20) DEFAULT NULL COMMENT '/',
  `yield_reduce_percent` decimal(5,2) DEFAULT NULL COMMENT ' (%)',
  `surveyor` varchar(100) DEFAULT NULL,
  `survey_date` date DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '0  2 ',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`report_third_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `crop_growth_report_third_zone`
--

DROP TABLE IF EXISTS `crop_growth_report_third_zone`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `crop_growth_report_third_zone` (
  `zone_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `report_third_id` bigint DEFAULT NULL COMMENT ' ID',
  `zone_name` varchar(50) DEFAULT NULL COMMENT '/...',
  `total_plants` int DEFAULT NULL,
  `empty_stalks` int DEFAULT NULL,
  `natural_disaster` varchar(200) DEFAULT NULL,
  `pest_disease` varchar(200) DEFAULT NULL,
  `fertilizer_effect` varchar(20) DEFAULT NULL COMMENT '/',
  `sort_order` int DEFAULT NULL,
  PRIMARY KEY (`zone_id`),
  KEY `idx_report_third_id` (`report_third_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `crop_yield_record`
--

DROP TABLE IF EXISTS `crop_yield_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `crop_yield_record` (
  `yield_record_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint DEFAULT NULL COMMENT ' ID',
  `land_name` varchar(255) DEFAULT NULL,
  `zone_count` int DEFAULT NULL,
  `yield_per_mu` decimal(10,2) DEFAULT NULL COMMENT ' (/)',
  `yield_per_hectare` decimal(10,2) DEFAULT NULL COMMENT ' (/)',
  `grains_per_ear` int DEFAULT NULL,
  `hundred_grain_weight` decimal(10,2) DEFAULT NULL COMMENT ' (g)',
  `effective_ears_per_mu` int DEFAULT NULL,
  `moisture_content` decimal(5,2) DEFAULT NULL COMMENT ' (%)',
  `surveyor` varchar(100) DEFAULT NULL,
  `survey_date` date DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '0  2 ',
  `create_by` varchar(64) DEFAULT '',
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT '',
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`yield_record_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `crop_yield_record_zone`
--

DROP TABLE IF EXISTS `crop_yield_record_zone`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `crop_yield_record_zone` (
  `zone_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `yield_record_id` bigint DEFAULT NULL COMMENT ' ID',
  `zone_name` varchar(50) DEFAULT NULL COMMENT '/...',
  `effective_ears` int DEFAULT NULL,
  `sort_order` int DEFAULT NULL,
  PRIMARY KEY (`zone_id`),
  KEY `idx_yield_record_id` (`yield_record_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `ext_upgrade`
--

DROP TABLE IF EXISTS `ext_upgrade`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ext_upgrade` (
  `record_id` bigint NOT NULL AUTO_INCREMENT COMMENT '璁板綍ID',
  `update_type` char(2) DEFAULT '0' COMMENT '鍗囩骇绫诲瀷',
  `is_force_update` char(1) DEFAULT '0' COMMENT '鏄惁寮哄埗鍗囩骇',
  `android_url` varchar(150) DEFAULT '' COMMENT 'apk鍗囩骇鍦板潃',
  `ios_url` varchar(150) DEFAULT '' COMMENT 'ios鍗囩骇鍦板潃',
  `con` varchar(100) DEFAULT '0' COMMENT '鍗囩骇鍐呭鎻忚堪',
  `version` varchar(50) DEFAULT '' COMMENT '鐗堟湰鍙?,
  `wgt_version` varchar(50) DEFAULT '' COMMENT 'wgt鐗堟湰鍙?,
  `version_name` varchar(50) DEFAULT '' COMMENT '鐗堟湰鍚嶇О',
  `version_code` varchar(50) DEFAULT '' COMMENT '搴旂敤鐗堟湰鍙?,
  `test_user` varchar(200) DEFAULT '' COMMENT '娴嬭瘯鐢ㄦ埛',
  `is_current` char(1) DEFAULT '0' COMMENT '鏄惁鍚敤 0涓嶅惎鐢?1鍚敤',
  `remark` varchar(2000) DEFAULT '' COMMENT '澶囨敞',
  `status` char(1) DEFAULT '0' COMMENT '鐘舵€?',
  `order_num` int DEFAULT '0' COMMENT '鎺掑簭',
  `create_by` varchar(128) DEFAULT '' COMMENT '鍒涘缓鑰匢D',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(128) DEFAULT '' COMMENT '淇敼浜篒D',
  `update_time` datetime DEFAULT NULL COMMENT '淇敼鏃堕棿',
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  PRIMARY KEY (`record_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb3 COMMENT='App鍗囩骇琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `gen_table`
--

DROP TABLE IF EXISTS `gen_table`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gen_table` (
  `table_id` bigint NOT NULL AUTO_INCREMENT COMMENT '缂栧彿',
  `table_name` varchar(200) DEFAULT '' COMMENT '琛ㄥ悕绉?,
  `table_comment` varchar(500) DEFAULT '' COMMENT '琛ㄦ弿杩?,
  `sub_table_name` varchar(64) DEFAULT NULL COMMENT '鍏宠仈瀛愯〃鐨勮〃鍚?,
  `sub_table_fk_name` varchar(64) DEFAULT NULL COMMENT '瀛愯〃鍏宠仈鐨勫閿悕',
  `class_name` varchar(100) DEFAULT '' COMMENT '瀹炰綋绫诲悕绉?,
  `tpl_category` varchar(200) DEFAULT 'crud' COMMENT '浣跨敤鐨勬ā鏉匡紙crud鍗曡〃鎿嶄綔 tree鏍戣〃鎿嶄綔锛?,
  `package_name` varchar(100) DEFAULT NULL COMMENT '鐢熸垚鍖呰矾寰?,
  `module_name` varchar(30) DEFAULT NULL COMMENT '鐢熸垚妯″潡鍚?,
  `business_name` varchar(30) DEFAULT NULL COMMENT '鐢熸垚涓氬姟鍚?,
  `function_name` varchar(50) DEFAULT NULL COMMENT '鐢熸垚鍔熻兘鍚?,
  `function_author` varchar(50) DEFAULT NULL COMMENT '鐢熸垚鍔熻兘浣滆€?,
  `gen_type` char(1) DEFAULT '0' COMMENT '鐢熸垚浠ｇ爜鏂瑰紡锛?zip鍘嬬缉鍖?1鑷畾涔夎矾寰勶級',
  `gen_path` varchar(200) DEFAULT '/' COMMENT '鐢熸垚璺緞锛堜笉濉粯璁ら」鐩矾寰勶級',
  `options` varchar(1000) DEFAULT NULL COMMENT '鍏跺畠鐢熸垚閫夐」',
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`table_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=76 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='浠ｇ爜鐢熸垚涓氬姟琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `gen_table_column`
--

DROP TABLE IF EXISTS `gen_table_column`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gen_table_column` (
  `column_id` bigint NOT NULL AUTO_INCREMENT COMMENT '缂栧彿',
  `table_id` varchar(64) DEFAULT NULL COMMENT '褰掑睘琛ㄧ紪鍙?,
  `column_name` varchar(200) DEFAULT NULL COMMENT '鍒楀悕绉?,
  `column_comment` varchar(500) DEFAULT NULL COMMENT '鍒楁弿杩?,
  `column_type` varchar(100) DEFAULT NULL COMMENT '鍒楃被鍨?,
  `java_type` varchar(500) DEFAULT NULL COMMENT 'JAVA绫诲瀷',
  `java_field` varchar(200) DEFAULT NULL COMMENT 'JAVA瀛楁鍚?,
  `is_pk` char(1) DEFAULT NULL COMMENT '鏄惁涓婚敭锛?鏄級',
  `is_increment` char(1) DEFAULT NULL COMMENT '鏄惁鑷锛?鏄級',
  `is_required` char(1) DEFAULT NULL COMMENT '鏄惁蹇呭～锛?鏄級',
  `is_insert` char(1) DEFAULT NULL COMMENT '鏄惁涓烘彃鍏ュ瓧娈碉紙1鏄級',
  `is_edit` char(1) DEFAULT NULL COMMENT '鏄惁缂栬緫瀛楁锛?鏄級',
  `is_list` char(1) DEFAULT NULL COMMENT '鏄惁鍒楄〃瀛楁锛?鏄級',
  `is_query` char(1) DEFAULT NULL COMMENT '鏄惁鏌ヨ瀛楁锛?鏄級',
  `query_type` varchar(200) DEFAULT 'EQ' COMMENT '鏌ヨ鏂瑰紡锛堢瓑浜庛€佷笉绛変簬銆佸ぇ浜庛€佸皬浜庛€佽寖鍥达級',
  `html_type` varchar(200) DEFAULT NULL COMMENT '鏄剧ず绫诲瀷锛堟枃鏈銆佹枃鏈煙銆佷笅鎷夋銆佸閫夋銆佸崟閫夋銆佹棩鏈熸帶浠讹級',
  `dict_type` varchar(200) DEFAULT '' COMMENT '瀛楀吀绫诲瀷',
  `sort` int DEFAULT NULL COMMENT '鎺掑簭',
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  PRIMARY KEY (`column_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=628 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='浠ｇ爜鐢熸垚涓氬姟琛ㄥ瓧娈?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_alert`
--

DROP TABLE IF EXISTS `iot_alert`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_alert` (
  `alert_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鍛婅ID',
  `alert_name` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL COMMENT '鍛婅鍚嶇О',
  `alert_level` tinyint NOT NULL COMMENT '鍛婅绾у埆锛?=鎻愰啋閫氱煡锛?=杞诲井闂锛?=涓ラ噸璀﹀憡锛?,
  `product_id` bigint NOT NULL COMMENT '浜у搧ID',
  `product_name` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL COMMENT '浜у搧鍚嶇О',
  `actions` json NOT NULL COMMENT '鎵ц鍔ㄤ綔',
  `status` tinyint(1) DEFAULT NULL COMMENT '鍛婅鐘舵€侊紙1-鍚姩锛?-鍋滄锛?,
  `message_type` varchar(16) DEFAULT NULL COMMENT '娑堟伅閫氱煡绫诲瀷[1,2,3]锛?=璁惧鍛婅锛?=鐭俊閫氱煡锛?=绉诲姩绔帹閫?,
  `create_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`alert_id`) USING BTREE,
  KEY `iot_alert_index_product_id` (`product_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=58 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='璁惧鍛婅';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_alert_log`
--

DROP TABLE IF EXISTS `iot_alert_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_alert_log` (
  `alert_log_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鍛婅ID',
  `alert_name` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL COMMENT '鍛婅鍚嶇О',
  `alert_level` tinyint NOT NULL COMMENT '鍛婅绾у埆锛?=鎻愰啋閫氱煡锛?=杞诲井闂锛?=涓ラ噸璀﹀憡锛?,
  `status` tinyint NOT NULL COMMENT '澶勭悊鐘舵€?1=涓嶉渶瑕佸鐞?2=鏈鐞?3=宸插鐞?',
  `serial_number` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL COMMENT '璁惧缂栧彿',
  `product_id` bigint NOT NULL COMMENT '浜у搧ID',
  `detail` json DEFAULT NULL COMMENT '鍛婅璇︽儏锛堝搴旂墿妯″瀷锛?,
  `create_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`alert_log_id`) USING BTREE,
  KEY `iot_alert_log_index_serial_number` (`serial_number`) USING BTREE,
  KEY `iot_alert_log_index_product_id` (`product_id`) USING BTREE,
  KEY `iot_alert_log_index_create_time` (`create_time`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=763 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='璁惧鍛婅鏃ュ織';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_alert_trigger`
--

DROP TABLE IF EXISTS `iot_alert_trigger`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_alert_trigger` (
  `alert_trigger_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鍛婅瑙﹀彂鍣↖D',
  `alert_id` bigint NOT NULL COMMENT '鍦烘櫙ID',
  `status` tinyint(1) NOT NULL COMMENT '鍛婅鐘舵€侊紙1-鍚姩锛?-鍋滄锛?,
  `source` tinyint(1) NOT NULL COMMENT '瑙﹀彂婧愶紙1=璁惧瑙﹀彂锛?=瀹氭椂瑙﹀彂锛?,
  `id` varchar(32) DEFAULT NULL COMMENT '鐗╂ā鍨嬫爣璇嗙',
  `name` varchar(64) DEFAULT NULL COMMENT '鐗╂ā鍨嬪悕绉?,
  `value` varchar(64) DEFAULT NULL COMMENT '鐗╂ā鍨嬪€?,
  `operator` varchar(8) DEFAULT NULL COMMENT '鎿嶄綔绗?,
  `type` tinyint(1) DEFAULT NULL COMMENT '鐗╂ā鍨嬬被鍒紙1=灞炴€э紝2=鍔熻兘锛?=浜嬩欢锛?=璁惧鍗囩骇锛?=璁惧涓婄嚎锛?=璁惧涓嬬嚎锛?,
  `product_id` bigint DEFAULT NULL COMMENT '浜у搧ID',
  `product_name` varchar(64) DEFAULT NULL COMMENT '浜у搧鍚嶇О',
  `job_id` bigint DEFAULT NULL COMMENT '浠诲姟ID',
  `cron_expression` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT '' COMMENT 'cron鎵ц琛ㄨ揪寮?,
  `is_advance` tinyint(1) DEFAULT NULL COMMENT '鏄惁璇︾粏corn琛ㄨ揪寮忥紙1=鏄紝0=鍚︼級',
  PRIMARY KEY (`alert_trigger_id`) USING BTREE,
  KEY `iot_alert_trigger_index_alert_id` (`alert_id`) USING BTREE,
  KEY `iot_alert_trigger_index_product_id` (`product_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=208 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='鍛婅瑙﹀彂鍣?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_category`
--

DROP TABLE IF EXISTS `iot_category`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_category` (
  `category_id` bigint NOT NULL AUTO_INCREMENT COMMENT '浜у搧鍒嗙被ID',
  `category_name` varchar(64) NOT NULL COMMENT '浜у搧鍒嗙被鍚嶇О',
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `is_sys` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁绯荤粺閫氱敤锛?-鍚︼紝1-鏄級',
  `parent_id` bigint DEFAULT NULL COMMENT '鐖剁骇ID',
  `order_num` int DEFAULT NULL COMMENT '鏄剧ず椤哄簭',
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`category_id`) USING BTREE,
  KEY `iot_category_index_tenant_id` (`tenant_id`) USING BTREE,
  KEY `iot_category_index_parent_id` (`parent_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='浜у搧鍒嗙被';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_device`
--

DROP TABLE IF EXISTS `iot_device`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_device` (
  `device_id` bigint NOT NULL AUTO_INCREMENT COMMENT '璁惧ID',
  `device_name` varchar(64) NOT NULL COMMENT '璁惧鍚嶇О',
  `product_id` bigint NOT NULL COMMENT '浜у搧ID',
  `product_name` varchar(64) NOT NULL COMMENT '浜у搧鍚嶇О',
  `land_id` bigint NOT NULL DEFAULT '0',
  `land_name` varchar(50) NOT NULL DEFAULT '',
  `user_id` bigint NOT NULL COMMENT '鐢ㄦ埛ID',
  `user_name` varchar(30) NOT NULL DEFAULT '' COMMENT '鐢ㄦ埛鏄电О',
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `serial_number` varchar(64) NOT NULL COMMENT '璁惧缂栧彿',
  `firmware_version` float(11,2) NOT NULL COMMENT '鍥轰欢鐗堟湰',
  `status` tinyint(1) NOT NULL DEFAULT '1' COMMENT '璁惧鐘舵€侊紙1-鏈縺娲伙紝2-绂佺敤锛?-鍦ㄧ嚎锛?-绂荤嚎锛?,
  `rssi` tinyint DEFAULT NULL COMMENT '淇″彿寮哄害锛圽r\n淇″彿鏋佸ソ4鏍糩-55鈥?0]锛孿r\n淇″彿濂?鏍糩-70鈥?-55]锛孿r\n淇″彿涓€鑸?鏍糩-85鈥?-70]锛孿r\n淇″彿宸?鏍糩-100鈥?-85]锛?,
  `is_shadow` tinyint(1) DEFAULT NULL COMMENT '鏄惁鍚敤璁惧褰卞瓙(0=绂佺敤锛?=鍚敤)',
  `location_way` tinyint(1) DEFAULT NULL COMMENT '瀹氫綅鏂瑰紡(1=ip鑷姩瀹氫綅锛?=璁惧瀹氫綅锛?=鑷畾涔?',
  `things_model_value` json DEFAULT NULL COMMENT '鐗╂ā鍨嬪€?,
  `network_address` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '璁惧鎵€鍦ㄥ湴鍧€',
  `network_ip` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '璁惧鍏ョ綉IP',
  `longitude` double(11,6) DEFAULT NULL COMMENT '璁惧缁忓害',
  `latitude` double(11,6) DEFAULT NULL COMMENT '璁惧绾害',
  `active_time` datetime DEFAULT NULL COMMENT '婵€娲绘椂闂?,
  `summary` json DEFAULT NULL COMMENT '璁惧鎽樿锛屾牸寮廩{"name":"device"},{"chip":"esp8266"}]',
  `img_url` varchar(255) DEFAULT NULL COMMENT '鍥剧墖鍦板潃',
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`device_id`) USING BTREE,
  UNIQUE KEY `iot_device_index_serial_number` (`serial_number`) USING BTREE,
  KEY `iot_device_index_product_id` (`product_id`) USING BTREE,
  KEY `iot_device_index_tanant_id` (`tenant_id`) USING BTREE,
  KEY `iot_device_index_user_id` (`user_id`) USING BTREE,
  KEY `iot_device_index_create_time` (`create_time`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=156 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='璁惧';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_device_group`
--

DROP TABLE IF EXISTS `iot_device_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_device_group` (
  `device_id` bigint NOT NULL COMMENT '璁惧ID',
  `group_id` bigint NOT NULL COMMENT '鍒嗙粍ID',
  PRIMARY KEY (`device_id`,`group_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='璁惧鍒嗙粍';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_device_job`
--

DROP TABLE IF EXISTS `iot_device_job`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_device_job` (
  `job_id` bigint NOT NULL AUTO_INCREMENT COMMENT '浠诲姟ID',
  `job_name` varchar(64) NOT NULL DEFAULT '' COMMENT '浠诲姟鍚嶇О',
  `job_group` varchar(64) NOT NULL DEFAULT 'DEFAULT' COMMENT '浠诲姟缁勫悕',
  `cron_expression` varchar(255) DEFAULT '' COMMENT 'cron鎵ц琛ㄨ揪寮?,
  `misfire_policy` varchar(20) DEFAULT '3' COMMENT '璁″垝鎵ц閿欒绛栫暐锛?绔嬪嵆鎵ц 2鎵ц涓€娆?3鏀惧純鎵ц锛?,
  `concurrent` char(1) DEFAULT '1' COMMENT '鏄惁骞跺彂鎵ц锛?鍏佽 1绂佹锛?,
  `status` char(1) DEFAULT '0' COMMENT '鐘舵€侊紙0姝ｅ父 1鏆傚仠锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT '' COMMENT '澶囨敞淇℃伅',
  `device_id` bigint DEFAULT NULL COMMENT '璁惧ID',
  `serial_number` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL COMMENT '璁惧缂栧彿',
  `device_name` varchar(64) DEFAULT NULL COMMENT '璁惧鍚嶇О',
  `is_advance` tinyint(1) DEFAULT NULL COMMENT '鏄惁璇︾粏corn琛ㄨ揪寮忥紙1=鏄紝0=鍚︼級',
  `actions` json DEFAULT NULL COMMENT '鎵ц鐨勫姩浣滈泦鍚?,
  `job_type` tinyint(1) DEFAULT NULL COMMENT '浠诲姟绫诲瀷锛?=璁惧瀹氭椂锛?=璁惧鍛婅锛?=鍦烘櫙鑱斿姩锛?,
  `product_id` bigint DEFAULT NULL COMMENT '浜у搧ID',
  `product_name` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL COMMENT '浜у搧鍚嶇О',
  `scene_id` bigint DEFAULT NULL COMMENT '鍦烘櫙鑱斿姩ID',
  `alert_id` bigint DEFAULT NULL COMMENT '鍛婅ID',
  `alert_trigger` json DEFAULT NULL COMMENT '瀹氭椂鍛婅瑙﹀彂鍣?,
  PRIMARY KEY (`job_id`,`job_name`,`job_group`) USING BTREE,
  KEY `iot_device_job_index_device_id` (`device_id`) USING BTREE,
  KEY `iot_device_job_index_product_id` (`product_id`) USING BTREE,
  KEY `iot_device_job_index_scene_id` (`scene_id`) USING BTREE,
  KEY `iot_device_job_index_alert_id` (`alert_id`) USING BTREE,
  KEY `iot_device_job_index_serial_number` (`serial_number`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='璁惧瀹氭椂';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_device_job_log`
--

DROP TABLE IF EXISTS `iot_device_job_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_device_job_log` (
  `job_log_id` bigint NOT NULL AUTO_INCREMENT COMMENT '浠诲姟鏃ュ織ID',
  `job_name` varchar(64) NOT NULL COMMENT '浠诲姟鍚嶇О',
  `job_id` bigint NOT NULL COMMENT '浠诲姟ID',
  `job_group` varchar(64) NOT NULL COMMENT '浠诲姟缁勫悕',
  `device_name` varchar(500) NOT NULL COMMENT '璁惧鍚嶇О',
  `job_message` varchar(500) DEFAULT NULL COMMENT '鏃ュ織淇℃伅',
  `status` char(1) DEFAULT '0' COMMENT '鎵ц鐘舵€侊紙0姝ｅ父 1澶辫触锛?,
  `exception_info` varchar(2000) DEFAULT '' COMMENT '寮傚父淇℃伅',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  PRIMARY KEY (`job_log_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=61 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='璁惧瀹氭椂浠诲姟鏃ュ織琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_device_log`
--

DROP TABLE IF EXISTS `iot_device_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_device_log` (
  `log_id` bigint NOT NULL AUTO_INCREMENT COMMENT '璁惧鏃ュ織ID',
  `identity` varchar(64) NOT NULL COMMENT '鏍囪瘑绗?,
  `log_type` tinyint(1) NOT NULL COMMENT '绫诲瀷锛?=灞炴€т笂鎶ワ紝2=璋冪敤鍔熻兘锛?=浜嬩欢涓婃姤锛?=璁惧鍗囩骇锛?=璁惧涓婄嚎锛?=璁惧绂荤嚎锛?,
  `log_value` varchar(64) NOT NULL COMMENT '鏃ュ織鍊?,
  `device_id` bigint DEFAULT NULL COMMENT '璁惧ID',
  `device_name` varchar(64) DEFAULT NULL COMMENT '璁惧鍚嶇О',
  `serial_number` varchar(64) DEFAULT NULL COMMENT '璁惧缂栧彿',
  `is_monitor` tinyint(1) unsigned zerofill NOT NULL DEFAULT '0' COMMENT '鏄惁鐩戞祴鏁版嵁锛?=鏄紝0=鍚︼級',
  `mode` tinyint(1) unsigned zerofill NOT NULL DEFAULT '0' COMMENT '妯″紡(1=褰卞瓙妯″紡锛?=鍦ㄧ嚎妯″紡锛?=鍏朵粬)',
  `user_id` bigint DEFAULT NULL COMMENT '鐢ㄦ埛ID',
  `user_name` varchar(30) DEFAULT '' COMMENT '鐢ㄦ埛鏄电О',
  `tenant_id` bigint DEFAULT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `remark` varchar(200) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`log_id`) USING BTREE,
  KEY `iot_device_log_index_serial_number` (`serial_number`) USING BTREE,
  KEY `iot_device_log_index_tenant_id` (`tenant_id`) USING BTREE,
  KEY `iot_device_log_index_user_id` (`user_id`) USING BTREE,
  KEY `iot_device_log_index_device_id` (`device_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=62672 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='璁惧鏃ュ織';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_device_user`
--

DROP TABLE IF EXISTS `iot_device_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_device_user` (
  `device_id` bigint NOT NULL COMMENT '璁惧ID',
  `user_id` bigint NOT NULL COMMENT '鐢ㄦ埛ID',
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `device_name` varchar(64) NOT NULL COMMENT '璁惧鍚嶇О',
  `phonenumber` varchar(11) DEFAULT NULL COMMENT '鎵嬫満鍙风爜',
  `user_name` varchar(30) NOT NULL DEFAULT '' COMMENT '鐢ㄦ埛鏄电О',
  `is_owner` tinyint NOT NULL COMMENT '鏄惁涓鸿澶囨墍鏈夎€咃紙0=鍚︼紝1=鏄級',
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`device_id`,`user_id`) USING BTREE,
  KEY `iot_device_user_index_user_id` (`user_id`) USING BTREE,
  KEY `iot_device_user_index_tenant_id` (`tenant_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='璁惧鐢ㄦ埛';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_firmware`
--

DROP TABLE IF EXISTS `iot_firmware`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_firmware` (
  `firmware_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鍥轰欢ID',
  `firmware_name` varchar(64) NOT NULL COMMENT '鍥轰欢鍚嶇О',
  `product_id` bigint NOT NULL COMMENT '浜у搧ID',
  `product_name` varchar(64) NOT NULL COMMENT '浜у搧鍚嶇О',
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `is_sys` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁绯荤粺閫氱敤锛?-鍚︼紝1-鏄級',
  `is_latest` tinyint(1) NOT NULL COMMENT '鏄惁鏈€鏂扮増鏈紙0-鍚︼紝1-鏄級',
  `version` float(11,2) NOT NULL DEFAULT '0.10' COMMENT '鍥轰欢鐗堟湰',
  `file_path` varchar(255) NOT NULL DEFAULT '' COMMENT '鏂囦欢璺緞',
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`firmware_id`) USING BTREE,
  KEY `iot_firmware_index_product_id` (`product_id`) USING BTREE,
  KEY `iot_firmware_index_tenant_id` (`tenant_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='浜у搧鍥轰欢';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_firmware_task`
--

DROP TABLE IF EXISTS `iot_firmware_task`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_firmware_task` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '涓婚敭',
  `task_name` varchar(60) NOT NULL DEFAULT '' COMMENT '浠诲姟鍚嶇О',
  `firmware_id` bigint unsigned NOT NULL COMMENT '鍏宠仈鍥轰欢ID',
  `upgrade_type` int NOT NULL DEFAULT '1' COMMENT '1:鎸囧畾璁惧 2:浜у搧绾у埆',
  `create_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `task_desc` varchar(255) NOT NULL DEFAULT '',
  `device_amount` int NOT NULL DEFAULT '0' COMMENT '閫変腑鐨勮澶囨€绘暟',
  `del_flag` int NOT NULL DEFAULT '0',
  `book_time` timestamp NULL DEFAULT NULL COMMENT '棰勫畾鏃堕棿鍗囩骇',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_firmware_task_detail`
--

DROP TABLE IF EXISTS `iot_firmware_task_detail`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_firmware_task_detail` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `task_id` bigint unsigned NOT NULL DEFAULT '0',
  `serial_number` varchar(64) NOT NULL DEFAULT '' COMMENT '璁惧缂栫爜',
  `upgrade_status` int NOT NULL DEFAULT '0' COMMENT '0:绛夊緟鍗囩骇 1:宸插彂閫佽澶?2:璁惧鏀跺埌  3:鍗囩骇鎴愬姛 4:鍗囩骇澶辫触',
  `create_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `detail_msg` varchar(100) NOT NULL DEFAULT '' COMMENT '鎻忚堪',
  `message_id` varchar(100) NOT NULL DEFAULT '' COMMENT '娑堟伅ID',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `UNI` (`message_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_goview_project`
--

DROP TABLE IF EXISTS `iot_goview_project`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_goview_project` (
  `id` varchar(50) NOT NULL COMMENT '涓婚敭',
  `project_name` varchar(255) NOT NULL COMMENT '椤圭洰鍚嶇О',
  `state` int NOT NULL DEFAULT '0' COMMENT '椤圭洰鐘舵€乕0鏈彂甯?1鍙戝竷]',
  `index_image` varchar(255) DEFAULT NULL COMMENT '棣栭〉鍥剧墖',
  `del_flag` int NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鐘舵€乕1鍒犻櫎,-1鏈垹闄',
  `create_time` datetime NOT NULL COMMENT '鍒涘缓鏃堕棿',
  `create_by` varchar(50) DEFAULT NULL COMMENT '鍒涘缓浜篿d',
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remarks` varchar(255) DEFAULT NULL COMMENT '椤圭洰浠嬬粛',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='椤圭洰琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_goview_project_data`
--

DROP TABLE IF EXISTS `iot_goview_project_data`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_goview_project_data` (
  `id` varchar(50) NOT NULL COMMENT '涓婚敭',
  `project_id` varchar(50) NOT NULL COMMENT '椤圭洰id',
  `content` longblob COMMENT '瀛樺偍鏁版嵁',
  `create_time` datetime NOT NULL COMMENT '鍒涘缓鏃堕棿',
  `create_by` varchar(50) DEFAULT NULL COMMENT '鍒涘缓浜篿d',
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='椤圭洰鏁版嵁鍏宠仈琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_group`
--

DROP TABLE IF EXISTS `iot_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_group` (
  `group_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鍒嗙粍ID',
  `group_name` varchar(64) NOT NULL COMMENT '鍒嗙粍鍚嶇О',
  `group_order` tinyint NOT NULL DEFAULT '0' COMMENT '鍒嗙粍鎺掑簭',
  `user_id` bigint NOT NULL COMMENT '鐢ㄦ埛ID',
  `user_name` varchar(30) NOT NULL DEFAULT '' COMMENT '鐢ㄦ埛鏄电О',
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`group_id`) USING BTREE,
  KEY `iot_group_index_user_id` (`user_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='璁惧鍒嗙粍';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_product`
--

DROP TABLE IF EXISTS `iot_product`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_product` (
  `product_id` bigint NOT NULL AUTO_INCREMENT COMMENT '浜у搧ID',
  `product_name` varchar(64) NOT NULL COMMENT '浜у搧鍚嶇О',
  `protocol_code` int DEFAULT NULL COMMENT '鍗忚缂栧彿',
  `category_id` bigint NOT NULL COMMENT '浜у搧鍒嗙被ID',
  `category_name` varchar(64) NOT NULL COMMENT '浜у搧鍒嗙被鍚嶇О',
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `is_sys` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁绯荤粺閫氱敤锛?-鍚︼紝1-鏄級',
  `is_authorize` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁鍚敤鎺堟潈鐮侊紙0-鍚︼紝1-鏄級',
  `mqtt_account` varchar(64) DEFAULT NULL COMMENT 'mqtt璐﹀彿',
  `mqtt_password` varchar(64) DEFAULT NULL COMMENT 'mqtt瀵嗙爜',
  `mqtt_secret` varchar(64) DEFAULT NULL COMMENT '浜у搧绉橀挜',
  `status` tinyint(1) DEFAULT NULL COMMENT '鐘舵€侊紙1-鏈彂甯冿紝2-宸插彂甯冿級',
  `things_models_json` json DEFAULT NULL COMMENT '鐗╂ā鍨婮SON锛堝睘鎬с€佸姛鑳姐€佷簨浠讹級',
  `device_type` tinyint(1) DEFAULT '1' COMMENT '璁惧绫诲瀷锛?-鐩磋繛璁惧銆?-缃戝叧璁惧銆?-鐩戞帶璁惧锛?,
  `network_method` tinyint(1) DEFAULT '1' COMMENT '鑱旂綉鏂瑰紡锛?=wifi銆?=铚傜獫(2G/3G/4G/5G)銆?=浠ュお缃戙€?=鍏朵粬锛?,
  `vertificate_method` tinyint(1) DEFAULT '1' COMMENT '璁よ瘉鏂瑰紡锛?-绠€鍗曡璇併€?-鍔犲瘑璁よ瘉銆?-绠€鍗?鍔犲瘑锛?,
  `img_url` varchar(255) DEFAULT NULL COMMENT '鍥剧墖鍦板潃',
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`product_id`) USING BTREE,
  KEY `iot_product_index_category_id` (`category_id`) USING BTREE,
  KEY `iot_product_index_tenant_id` (`tenant_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=103 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='浜у搧';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_product_authorize`
--

DROP TABLE IF EXISTS `iot_product_authorize`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_product_authorize` (
  `authorize_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鎺堟潈鐮両D',
  `authorize_code` varchar(32) NOT NULL COMMENT '鎺堟潈鐮?,
  `product_id` bigint NOT NULL COMMENT '浜у搧ID',
  `device_id` bigint DEFAULT NULL COMMENT '璁惧ID',
  `serial_number` varchar(64) DEFAULT NULL COMMENT '璁惧缂栧彿',
  `user_id` bigint DEFAULT NULL COMMENT '鐢ㄦ埛ID',
  `user_name` varchar(30) DEFAULT NULL COMMENT '鐢ㄦ埛鍚嶇О',
  `status` tinyint(1) DEFAULT NULL COMMENT '鐘舵€侊紙1-鏈娇鐢紝2-浣跨敤涓級',
  `del_flag` char(1) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime NOT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`authorize_id`) USING BTREE,
  KEY `iot_product_authorize_index_product_id` (`product_id`) USING BTREE,
  KEY `iot_product_authorize_index_device_id` (`device_id`) USING BTREE,
  KEY `iot_product_authorize_index_serial_number` (`serial_number`) USING BTREE,
  KEY `iot_product_authorize_index_user_id` (`user_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='浜у搧鎺堟潈鐮佽〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_product_layout`
--

DROP TABLE IF EXISTS `iot_product_layout`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_product_layout` (
  `layout_id` bigint unsigned NOT NULL AUTO_INCREMENT COMMENT '璁板綍ID',
  `user_id` bigint unsigned NOT NULL DEFAULT '0' COMMENT '鐢ㄦ埛ID',
  `product_id` bigint unsigned NOT NULL DEFAULT '0' COMMENT '浜у搧ID',
  `identifier` varchar(50) NOT NULL DEFAULT '' COMMENT '鏍囧織绗?,
  `x` varchar(50) NOT NULL DEFAULT '' COMMENT 'x浣嶇疆',
  `y` varchar(50) NOT NULL DEFAULT '' COMMENT 'y浣嶇疆',
  `w` varchar(50) NOT NULL DEFAULT '' COMMENT '瀹藉害',
  `h` varchar(50) NOT NULL DEFAULT '' COMMENT '楂樺害',
  PRIMARY KEY (`layout_id`)
) ENGINE=InnoDB AUTO_INCREMENT=896 DEFAULT CHARSET=utf8mb3 COMMENT='浜у搧甯冨眬琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_protocol`
--

DROP TABLE IF EXISTS `iot_protocol`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_protocol` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `protocol_code` varchar(60) NOT NULL DEFAULT '' COMMENT '鍗忚缂栫爜',
  `protocol_name` varchar(60) NOT NULL DEFAULT '' COMMENT '鍗忚鍚嶇О',
  `protocol_file_url` varchar(500) NOT NULL DEFAULT '' COMMENT '鍗忚jar鍖?js鍖咃紝c绋嬪簭涓婁紶鍦板潃',
  `protocol_type` int NOT NULL DEFAULT '0' COMMENT '鍗忚绫诲瀷 0:鏈煡 1:jar锛?.js,3.c',
  `jar_sign` varchar(100) NOT NULL DEFAULT '' COMMENT '鍗忚鏂囦欢鎽樿(鏂囦欢鐨刴d5)',
  `create_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '鍒涘缓鏃堕棿',
  `update_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `protocol_status` int NOT NULL DEFAULT '0' COMMENT '0:鑽夌 1:鍚敤 2:鍋滅敤',
  `del_flag` int NOT NULL DEFAULT '0' COMMENT '0:姝ｅ父 1:鍒犻櫎',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `UNIQUE_CODE` (`protocol_code`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鍗忚琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_scene`
--

DROP TABLE IF EXISTS `iot_scene`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_scene` (
  `scene_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鍦烘櫙ID',
  `scene_name` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL COMMENT '鍦烘櫙鍚嶇О',
  `user_id` bigint NOT NULL COMMENT '鐢ㄦ埛ID',
  `user_name` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL COMMENT '鐢ㄦ埛鍚嶇О',
  `actions` json NOT NULL COMMENT '鎵ц鍔ㄤ綔',
  `status` tinyint(1) DEFAULT NULL COMMENT '鍦烘櫙鐘舵€侊紙1-鍚姩锛?-鍋滄锛?,
  `create_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`scene_id`) USING BTREE,
  KEY `iot_scene_index_user_id` (`user_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=72 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鍦烘櫙鑱斿姩';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_scene_trigger`
--

DROP TABLE IF EXISTS `iot_scene_trigger`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_scene_trigger` (
  `scene_trigger_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鍦烘櫙瑙﹀彂鍣↖D',
  `scene_id` bigint NOT NULL COMMENT '鎵€灞炲満鏅疘D',
  `status` tinyint(1) NOT NULL COMMENT '鍛婅鐘舵€侊紙1-鍚姩锛?-鍋滄锛?,
  `source` tinyint(1) NOT NULL COMMENT '瑙﹀彂婧愶紙1=璁惧瑙﹀彂锛?=瀹氭椂瑙﹀彂锛?,
  `id` varchar(32) DEFAULT NULL COMMENT '鐗╂ā鍨嬫爣璇嗙',
  `name` varchar(64) DEFAULT NULL COMMENT '鐗╂ā鍨嬪悕绉?,
  `value` varchar(64) DEFAULT NULL COMMENT '鐗╂ā鍨嬪€?,
  `operator` varchar(8) DEFAULT NULL COMMENT '鎿嶄綔绗?,
  `type` tinyint(1) DEFAULT NULL COMMENT '鐗╂ā鍨嬬被鍒紙1=灞炴€э紝2=鍔熻兘锛?=浜嬩欢锛?=璁惧鍗囩骇锛?=璁惧涓婄嚎锛?=璁惧涓嬬嚎锛?,
  `device_id` bigint DEFAULT NULL COMMENT '璁惧ID',
  `device_name` varchar(64) DEFAULT NULL COMMENT '璁惧鍚嶇О',
  `serial_number` varchar(64) DEFAULT NULL COMMENT '璁惧缂栧彿',
  `product_id` bigint DEFAULT NULL COMMENT '浜у搧ID',
  `product_name` varchar(64) DEFAULT NULL COMMENT '浜у搧鍚嶇О',
  `job_id` bigint DEFAULT NULL COMMENT '浠诲姟ID',
  `cron_expression` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT '' COMMENT 'cron鎵ц琛ㄨ揪寮?,
  `is_advance` tinyint(1) DEFAULT NULL COMMENT '鏄惁璇︾粏corn琛ㄨ揪寮忥紙1=鏄紝0=鍚︼級',
  PRIMARY KEY (`scene_trigger_id`) USING BTREE,
  KEY `iot_scene_trigger_index_scene_id` (`scene_id`) USING BTREE,
  KEY `iot_scene_trigger_index_device_id` (`device_id`) USING BTREE,
  KEY `iot_scene_trigger_index_serial_number` (`serial_number`) USING BTREE,
  KEY `iot_scene_trigger_index_product_id` (`product_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=228 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='鍦烘櫙鑱斿姩瑙﹀彂鍣?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_social_platform`
--

DROP TABLE IF EXISTS `iot_social_platform`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_social_platform` (
  `social_platform_id` int NOT NULL AUTO_INCREMENT COMMENT '绗笁鏂圭櫥褰曞钩鍙颁富閿?,
  `platform` varchar(32) NOT NULL COMMENT '绗笁鏂圭櫥褰曞钩鍙?,
  `status` char(1) NOT NULL DEFAULT '0' COMMENT ' 0:鍚敤 ,1:绂佺敤',
  `client_id` varchar(48) NOT NULL COMMENT '绗笁鏂瑰钩鍙扮敵璇稩d',
  `secret_key` varchar(48) NOT NULL COMMENT '绗笁鏂瑰钩鍙板瘑閽?,
  `redirect_uri` varchar(120) NOT NULL COMMENT '鐢ㄦ埛璁よ瘉鍚庤烦杞湴鍧€',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囪浣?0浠ｈ〃瀛樺湪锛?浠ｈ〃鍒犻櫎)',
  `create_by` varchar(64) NOT NULL COMMENT '鍒涘缓鑰?,
  `create_time` datetime NOT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `update_by` varchar(64) DEFAULT NULL COMMENT '鏇存柊鑰?,
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  `bind_uri` varchar(128) NOT NULL COMMENT '缁戝畾娉ㄥ唽鐧诲綍uri,http://localhost/login?bindId=',
  `redirect_login_uri` varchar(128) NOT NULL COMMENT '璺宠浆鐧诲綍uri,http://localhost/login?loginId=',
  `error_msg_uri` varchar(128) NOT NULL COMMENT '閿欒鎻愮ずuri,http://localhost/login?errorId=',
  PRIMARY KEY (`social_platform_id`) USING BTREE,
  UNIQUE KEY `iot_social_platform_platform_uindex` (`platform`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='绗笁鏂圭櫥褰曞钩鍙版帶鍒?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_social_user`
--

DROP TABLE IF EXISTS `iot_social_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_social_user` (
  `social_user_id` int NOT NULL AUTO_INCREMENT COMMENT '绗笁鏂圭郴缁熺敤鎴疯〃涓婚敭',
  `uuid` varchar(32) NOT NULL COMMENT '绗笁鏂圭郴缁熺殑鍞竴ID',
  `source` varchar(32) NOT NULL COMMENT '绗笁鏂圭敤鎴锋潵婧?,
  `access_token` varchar(64) NOT NULL COMMENT '鐢ㄦ埛鐨勬巿鏉冧护鐗?,
  `expire_in` int DEFAULT NULL COMMENT '绗笁鏂圭敤鎴风殑鎺堟潈浠ょ墝鐨勬湁鏁堟湡锛堥儴鍒嗗钩鍙板彲鑳芥病鏈夛級',
  `refresh_token` varchar(64) DEFAULT NULL COMMENT '鍒锋柊浠ょ墝(閮ㄥ垎骞冲彴鍙兘娌℃湁)',
  `open_id` varchar(64) DEFAULT NULL COMMENT '绗笁鏂圭敤鎴风殑 open id锛堥儴鍒嗗钩鍙板彲鑳芥病鏈夛級',
  `uid` varchar(64) DEFAULT NULL COMMENT '绗笁鏂圭敤鎴风殑 ID(閮ㄥ垎骞冲彴鍙兘娌℃湁)',
  `access_code` varchar(64) DEFAULT NULL COMMENT '涓埆骞冲彴鐨勬巿鏉冧俊鎭紙閮ㄥ垎骞冲彴鍙兘娌℃湁锛?,
  `union_id` varchar(64) DEFAULT NULL COMMENT '绗笁鏂圭敤鎴风殑 union id(閮ㄥ垎骞冲彴鍙兘娌℃湁)',
  `scope` varchar(64) DEFAULT NULL COMMENT '绗笁鏂圭敤鎴锋巿浜堢殑鏉冮檺(閮ㄥ垎骞冲彴鍙兘娌℃湁)',
  `token_type` varchar(64) DEFAULT NULL COMMENT '涓埆骞冲彴鐨勬巿鏉冧俊鎭紙閮ㄥ垎骞冲彴鍙兘娌℃湁锛?,
  `id_token` varchar(64) DEFAULT NULL COMMENT 'id token锛堥儴鍒嗗钩鍙板彲鑳芥病鏈夛級',
  `mac_algorithm` varchar(64) DEFAULT NULL COMMENT '灏忕背骞冲彴鐢ㄦ埛鐨勯檮甯﹀睘鎬э紙閮ㄥ垎骞冲彴鍙兘娌℃湁锛?,
  `mac_key` varchar(64) DEFAULT NULL COMMENT '灏忕背骞冲彴鐢ㄦ埛鐨勯檮甯﹀睘鎬?閮ㄥ垎骞冲彴鍙兘娌℃湁)',
  `code` varchar(64) DEFAULT NULL COMMENT '鐢ㄦ埛鐨勬巿鏉僣ode锛堥儴鍒嗗钩鍙板彲鑳芥病鏈夛級',
  `oauth_token` varchar(64) DEFAULT NULL COMMENT 'Twitter骞冲彴鐢ㄦ埛鐨勯檮甯﹀睘鎬?閮ㄥ垎骞冲彴鍙兘娌℃湁)',
  `oauth_token_secret` varchar(64) DEFAULT NULL COMMENT 'Twitter骞冲彴鐢ㄦ埛鐨勯檮甯﹀睘鎬?閮ㄥ垎骞冲彴鍙兘娌℃湁)',
  `create_time` datetime NOT NULL COMMENT '鍒涘缓鏃堕棿',
  `create_by` varchar(64) NOT NULL COMMENT '鍒涘缓鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `update_by` varchar(64) DEFAULT NULL COMMENT '鏇存柊鑰?,
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囪浣?0浠ｈ〃瀛樺湪,2浠ｈ〃鍒犻櫎)',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '缁戝畾鐘舵€?0:鏈粦瀹?1:缁戝畾)',
  `sys_user_id` int DEFAULT NULL COMMENT '鐢ㄦ埛ID',
  `username` varchar(64) DEFAULT NULL COMMENT '鐢ㄦ埛鍚?,
  `nickname` varchar(64) DEFAULT NULL COMMENT '鐢ㄦ埛鏄电О',
  `avatar` varchar(256) DEFAULT NULL COMMENT '鐢ㄦ埛澶村儚',
  `gender` tinyint DEFAULT NULL COMMENT '鐢ㄦ埛鎬у埆',
  UNIQUE KEY `iot_social_user_pk` (`social_user_id`) USING BTREE,
  UNIQUE KEY `iot_social_user_unique_key` (`uuid`,`source`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='绗笁鏂圭櫥褰曠敤鎴?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_things_model`
--

DROP TABLE IF EXISTS `iot_things_model`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_things_model` (
  `model_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鐗╂ā鍨婭D',
  `model_name` varchar(64) NOT NULL COMMENT '鐗╂ā鍨嬪悕绉?,
  `product_id` bigint NOT NULL COMMENT '浜у搧ID',
  `product_name` varchar(64) NOT NULL COMMENT '浜у搧鍚嶇О',
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `identifier` varchar(32) NOT NULL COMMENT '鏍囪瘑绗︼紝浜у搧涓嬪敮涓€',
  `type` tinyint(1) NOT NULL COMMENT '妯″瀷绫诲埆锛?-灞炴€э紝2-鍔熻兘锛?-浜嬩欢锛?,
  `datatype` varchar(64) NOT NULL COMMENT '鏁版嵁绫诲瀷锛坕nteger銆乨ecimal銆乻tring銆乥ool銆乤rray銆乪num锛?,
  `specs` json NOT NULL COMMENT '鏁版嵁瀹氫箟',
  `is_Top` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁棣栭〉鏄剧ず锛?-鍚︼紝1-鏄級',
  `is_Monitor` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁瀹炴椂鐩戞祴锛?-鍚︼紝1-鏄級',
  `is_readonly` tinyint(1) DEFAULT '0' COMMENT '鏄惁鍙鏁版嵁(0-鍚︼紝1-鏄?',
  `model_order` int DEFAULT '0' COMMENT '鎺掑簭锛屽€艰秺澶э紝鎺掑簭瓒婇潬鍓?,
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`model_id`) USING BTREE,
  KEY `iot_things_model_index_product_id` (`product_id`) USING BTREE,
  KEY `iot_things_model_index_tenant_id` (`tenant_id`) USING BTREE,
  KEY `iot_things_model_index_model_order` (`model_order`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=230 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='鐗╂ā鍨?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `iot_things_model_template`
--

DROP TABLE IF EXISTS `iot_things_model_template`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iot_things_model_template` (
  `template_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鐗╂ā鍨婭D',
  `template_name` varchar(64) NOT NULL COMMENT '鐗╂ā鍨嬪悕绉?,
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `identifier` varchar(32) NOT NULL COMMENT '鏍囪瘑绗︼紝浜у搧涓嬪敮涓€',
  `type` tinyint(1) NOT NULL COMMENT '妯″瀷绫诲埆锛?-灞炴€э紝2-鍔熻兘锛?-浜嬩欢锛?,
  `datatype` varchar(64) NOT NULL COMMENT '鏁版嵁绫诲瀷锛坕nteger銆乨ecimal銆乻tring銆乥ool銆乤rray銆乪num锛?,
  `specs` json NOT NULL COMMENT '鏁版嵁瀹氫箟',
  `is_sys` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁绯荤粺閫氱敤锛?-鍚︼紝1-鏄級',
  `is_Top` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁棣栭〉鏄剧ず锛?-鍚︼紝1-鏄級',
  `is_Monitor` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁瀹炴椂鐩戞祴锛?-鍚︼紝1-鏄級',
  `is_readonly` tinyint(1) DEFAULT '0' COMMENT '鏄惁鍙鏁版嵁(0-鍚︼紝1-鏄?',
  `model_order` int DEFAULT '0' COMMENT '鎺掑簭锛屽€艰秺澶э紝鎺掑簭瓒婇潬鍓?,
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`template_id`) USING BTREE,
  KEY `iot_things_model_template_index_tenant_id` (`tenant_id`) USING BTREE,
  KEY `iot_things_model_template_index_model_order` (`model_order`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='鐗╂ā鍨嬫ā鏉?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `land_aerial_spray`
--

DROP TABLE IF EXISTS `land_aerial_spray`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `land_aerial_spray` (
  `aerial_spray_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint DEFAULT NULL COMMENT ' ID',
  `land_name` varchar(255) DEFAULT NULL,
  `spray_times` int DEFAULT NULL,
  `operation_date_start` date DEFAULT NULL,
  `operation_date_end` date DEFAULT NULL,
  `material_id` bigint DEFAULT NULL COMMENT ' ID',
  `pesticide_name` varchar(255) DEFAULT NULL,
  `pesticide_amount` decimal(10,2) DEFAULT NULL,
  `is_dilution` char(1) DEFAULT '0' COMMENT '0  1 ',
  `dilution_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `spray_tool` varchar(100) DEFAULT NULL,
  `water_amount` decimal(10,2) DEFAULT NULL COMMENT '/',
  `operator_name` varchar(100) DEFAULT NULL,
  `operator_phone` varchar(20) DEFAULT NULL,
  `supervisor_name` varchar(100) DEFAULT NULL,
  `spray_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `actual_area` decimal(10,2) DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '0  2 ',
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
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `land_attachment`
--

DROP TABLE IF EXISTS `land_attachment`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `land_attachment` (
  `attachment_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint NOT NULL COMMENT ' ID',
  `file_name` varchar(255) NOT NULL,
  `file_url` varchar(500) NOT NULL COMMENT ' URL',
  `file_type` varchar(50) DEFAULT NULL COMMENT '//',
  `file_size` bigint DEFAULT NULL,
  `upload_by` varchar(64) DEFAULT '',
  `upload_time` datetime DEFAULT NULL,
  `remark` varchar(255) DEFAULT NULL,
  `del_flag` char(2) DEFAULT '0' COMMENT '0  2 ',
  `tenant_id` varchar(20) DEFAULT '000000' COMMENT ' ID',
  PRIMARY KEY (`attachment_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_tenant_id` (`tenant_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `land_plant_plan`
--

DROP TABLE IF EXISTS `land_plant_plan`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `land_plant_plan` (
  `plan_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint NOT NULL COMMENT ' ID',
  `land_name` varchar(100) DEFAULT NULL,
  `germplasm_id` bigint DEFAULT NULL COMMENT ' ID',
  `variety_name` varchar(100) DEFAULT NULL,
  `plant_mode` varchar(50) DEFAULT NULL,
  `plant_density` decimal(10,2) DEFAULT NULL COMMENT '/',
  `row_spacing` decimal(10,2) DEFAULT NULL COMMENT 'cm',
  `plant_spacing` decimal(10,2) DEFAULT NULL COMMENT 'cm',
  `sowing_depth` decimal(10,2) DEFAULT NULL COMMENT 'cm',
  `drip_depth` decimal(10,2) DEFAULT NULL COMMENT 'cm',
  `base_fertilizer` decimal(10,2) DEFAULT NULL COMMENT '/',
  `oral_fertilizer` decimal(10,2) DEFAULT NULL COMMENT '/',
  `plant_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`plan_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `land_sowing`
--

DROP TABLE IF EXISTS `land_sowing`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `land_sowing` (
  `sowing_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint NOT NULL COMMENT ' ID',
  `land_name` varchar(100) DEFAULT NULL,
  `machine_id` bigint DEFAULT NULL COMMENT ' ID',
  `machine_name` varchar(100) DEFAULT NULL,
  `sowing_start_date` date DEFAULT NULL,
  `sowing_end_date` date DEFAULT NULL,
  `machine_type` varchar(50) DEFAULT NULL COMMENT '//',
  `machine_number` varchar(50) DEFAULT NULL,
  `operator_name` varchar(50) DEFAULT NULL,
  `operator_phone` varchar(20) DEFAULT NULL,
  `test_status` varchar(10) DEFAULT NULL COMMENT '/',
  `supervisor_name` varchar(50) DEFAULT NULL,
  `sowing_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `actual_area` decimal(10,2) DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`sowing_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_machine_id` (`machine_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `land_subsoiling`
--

DROP TABLE IF EXISTS `land_subsoiling`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `land_subsoiling` (
  `subsoiling_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint DEFAULT NULL COMMENT ' ID',
  `land_name` varchar(255) DEFAULT NULL,
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `subsoiling_depth` decimal(10,2) DEFAULT NULL COMMENT ' (cm)',
  `is_compact` char(1) DEFAULT '0' COMMENT '0  1 ',
  `operator_name` varchar(100) DEFAULT NULL,
  `operator_phone` varchar(20) DEFAULT NULL,
  `supervisor_name` varchar(100) DEFAULT NULL,
  `subsoiling_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `actual_area` decimal(10,2) DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '0  2 ',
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
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `land_tillage`
--

DROP TABLE IF EXISTS `land_tillage`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `land_tillage` (
  `tillage_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint NOT NULL COMMENT ' ID',
  `land_name` varchar(100) DEFAULT NULL,
  `tillage_method` varchar(50) DEFAULT NULL COMMENT '//',
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `tillage_technique` varchar(50) DEFAULT NULL COMMENT '//',
  `operator_name` varchar(50) DEFAULT NULL,
  `operator_phone` varchar(20) DEFAULT NULL,
  `tillage_effect` varchar(10) DEFAULT NULL COMMENT '///',
  `tillage_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `actual_area` decimal(10,2) DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0',
  `create_by` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT NULL,
  `update_by` varchar(64) DEFAULT NULL,
  `update_time` datetime DEFAULT NULL,
  PRIMARY KEY (`tillage_id`),
  KEY `idx_land_id` (`land_id`),
  KEY `idx_land_name` (`land_name`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `land_tillage_fertilization`
--

DROP TABLE IF EXISTS `land_tillage_fertilization`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `land_tillage_fertilization` (
  `tillage_fertilization_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint DEFAULT NULL COMMENT ' ID',
  `land_name` varchar(255) DEFAULT NULL,
  `operation_date_start` date DEFAULT NULL,
  `operation_date_end` date DEFAULT NULL,
  `tillage_depth` decimal(5,2) DEFAULT NULL COMMENT 'cm',
  `tillage_depth_actual` decimal(5,2) DEFAULT NULL COMMENT 'cm',
  `fertilization_depth` decimal(5,2) DEFAULT NULL COMMENT 'cm',
  `fertilization_depth_actual` decimal(5,2) DEFAULT NULL COMMENT 'cm',
  `fertilizer_amount` decimal(10,2) DEFAULT NULL,
  `is_compacting` char(1) DEFAULT '0' COMMENT '0  1 ',
  `compacting_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `operator_name` varchar(100) DEFAULT NULL,
  `operator_phone` varchar(20) DEFAULT NULL,
  `supervisor_name` varchar(100) DEFAULT NULL,
  `tillage_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `fertilization_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '0  2 ',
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
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `land_weeding`
--

DROP TABLE IF EXISTS `land_weeding`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `land_weeding` (
  `weeding_id` bigint NOT NULL AUTO_INCREMENT COMMENT ' ID',
  `land_id` bigint DEFAULT NULL COMMENT ' ID',
  `land_name` varchar(255) DEFAULT NULL,
  `weeding_type` varchar(20) DEFAULT NULL COMMENT '/',
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `material_id` bigint DEFAULT NULL COMMENT ' ID',
  `pesticide_name` varchar(255) DEFAULT NULL,
  `pesticide_amount` decimal(10,2) DEFAULT NULL,
  `is_dilution` char(1) DEFAULT '0' COMMENT '0  1 ',
  `spray_tool` varchar(100) DEFAULT NULL,
  `water_amount` decimal(10,2) DEFAULT NULL COMMENT '/',
  `operator_name` varchar(100) DEFAULT NULL,
  `operator_phone` varchar(20) DEFAULT NULL,
  `weeding_images` varchar(1000) DEFAULT NULL COMMENT ' URL',
  `actual_area` decimal(10,2) DEFAULT NULL,
  `remark` varchar(500) DEFAULT NULL,
  `company_id` bigint DEFAULT NULL COMMENT ' ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '0  2 ',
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
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `media_server`
--

DROP TABLE IF EXISTS `media_server`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `media_server` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '娴佸獟浣撻厤缃甀D',
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `enabled` tinyint(1) DEFAULT NULL COMMENT '浣胯兘寮€鍏?,
  `protocol` varchar(10) NOT NULL DEFAULT '' COMMENT '榛樿鎾斁鍗忚',
  `ip` varchar(255) NOT NULL DEFAULT '' COMMENT '鏈嶅姟鍣╥p',
  `domain` varchar(128) NOT NULL DEFAULT '' COMMENT '鏈嶅姟鍣ㄥ煙鍚?,
  `secret` varchar(255) NOT NULL DEFAULT '' COMMENT '娴佸獟浣撳瘑閽?,
  `port_http` int NOT NULL DEFAULT '0' COMMENT 'http绔彛',
  `port_ws` int NOT NULL DEFAULT '0' COMMENT 'ws绔彛',
  `port_rtmp` int NOT NULL DEFAULT '0' COMMENT 'rtmp绔彛',
  `port_rtsp` int NOT NULL DEFAULT '0' COMMENT 'rtsp绔彛',
  `rtp_port_range` varchar(255) NOT NULL DEFAULT '' COMMENT 'rtp绔彛鑼冨洿',
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) NOT NULL DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime NOT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='娴佸獟浣撴湇鍔″櫒閰嶇疆';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `news`
--

DROP TABLE IF EXISTS `news`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `news` (
  `news_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鏂伴椈ID',
  `title` varchar(64) NOT NULL COMMENT '鏍囬',
  `content` text NOT NULL COMMENT '鍐呭',
  `img_url` varchar(128) NOT NULL COMMENT '灏侀潰',
  `is_top` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁缃《(0-缃《 1-缃《)',
  `is_banner` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏄惁banner(0-鏄痓anner 1-涓嶆槸banner)',
  `category_id` bigint NOT NULL COMMENT '鍒嗙被ID',
  `category_name` varchar(32) NOT NULL COMMENT '鍒嗙被鍚嶇О',
  `status` tinyint(1) NOT NULL DEFAULT '0' COMMENT '鏂伴椈鐘舵€侊紙0-鏈彂甯冿紝1-宸插彂甯冿級',
  `author` varchar(50) NOT NULL COMMENT '浣滆€?,
  `del_flag` char(1) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`news_id`) USING BTREE,
  KEY `news_index_category_id` (`category_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='鏂伴椈璧勮';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `news_category`
--

DROP TABLE IF EXISTS `news_category`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `news_category` (
  `category_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鍒嗙被ID',
  `category_name` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL COMMENT '鍒嗙被鍚嶇О',
  `order_num` int NOT NULL COMMENT '鏄剧ず椤哄簭',
  `del_flag` char(1) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`category_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鏂伴椈鍒嗙被';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `oauth_access_token`
--

DROP TABLE IF EXISTS `oauth_access_token`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `oauth_access_token` (
  `token_id` varchar(255) DEFAULT NULL,
  `token` blob,
  `authentication_id` varchar(255) DEFAULT NULL,
  `user_name` varchar(255) DEFAULT NULL,
  `client_id` varchar(255) DEFAULT NULL,
  `authentication` blob,
  `refresh_token` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `oauth_approvals`
--

DROP TABLE IF EXISTS `oauth_approvals`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `oauth_approvals` (
  `userId` varchar(255) DEFAULT NULL,
  `clientId` varchar(255) DEFAULT NULL,
  `scope` varchar(255) DEFAULT NULL,
  `status` varchar(10) DEFAULT NULL,
  `expiresAt` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `lastModifiedAt` timestamp NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `oauth_client_details`
--

DROP TABLE IF EXISTS `oauth_client_details`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `oauth_client_details` (
  `client_id` varchar(255) NOT NULL COMMENT '瀹㈡埛绔疘D',
  `resource_ids` varchar(255) DEFAULT NULL COMMENT '瀹㈡埛绔墍鑳借闂殑璧勬簮id闆嗗悎,澶氫釜璧勬簮鏃剁敤閫楀彿(,)鍒嗛殧',
  `client_secret` varchar(255) DEFAULT NULL COMMENT '瀹㈡埛绔閽?,
  `scope` varchar(255) DEFAULT NULL COMMENT '鏉冮檺鑼冨洿,鍙€夊€煎寘鎷瑀ead,write,trust;鑻ユ湁澶氫釜鏉冮檺鑼冨洿鐢ㄩ€楀彿(,)鍒嗛殧',
  `authorized_grant_types` varchar(255) DEFAULT NULL COMMENT '鎺堟潈妯″紡锛屽彲閫夊€煎寘鎷琣uthorization_code,password,refresh_token,implicit,client_credentials, 鑻ユ敮鎸佸涓猤rant_type鐢ㄩ€楀彿(,)鍒嗛殧',
  `web_server_redirect_uri` varchar(255) DEFAULT NULL COMMENT '鍥炶皟鍦板潃',
  `authorities` varchar(255) DEFAULT NULL COMMENT '鏉冮檺',
  `access_token_validity` int DEFAULT NULL COMMENT '璁惧畾瀹㈡埛绔殑access_token鐨勬湁鏁堟椂闂村€?鍗曚綅:绉?',
  `refresh_token_validity` int DEFAULT NULL COMMENT '璁惧畾瀹㈡埛绔殑refresh_token鐨勬湁鏁堟椂闂村€?鍗曚綅:绉?',
  `additional_information` text COMMENT '棰勭暀鐨勫瓧娈?鍦∣auth鐨勬祦绋嬩腑娌℃湁瀹為檯鐨勪娇鐢?鍙€?浣嗚嫢璁剧疆鍊?蹇呴』鏄疛SON鏍煎紡鐨勬暟鎹?,
  `autoapprove` varchar(255) DEFAULT NULL COMMENT '璁剧疆鐢ㄦ埛鏄惁鑷姩Approval鎿嶄綔, 榛樿鍊间负 ''false'', 鍙€夊€煎寘鎷?''true'',''false'', ''read'',''write''. \n璇ュ瓧娈靛彧閫傜敤浜巊rant_type="authorization_code"鐨勬儏鍐?褰撶敤鎴风櫥褰曟垚鍔熷悗,鑻ヨ鍊间负''true''鎴栨敮鎸佺殑scope鍊?鍒欎細璺宠繃鐢ㄦ埛Approve鐨勯〉闈? 鐩存帴鎺堟潈. ',
  `type` tinyint(1) DEFAULT NULL COMMENT '1=灏忓害(DuerOS),2=澶╃尗绮剧伒(ALiGenie),3=灏忕背灏忕埍',
  PRIMARY KEY (`client_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `oauth_client_token`
--

DROP TABLE IF EXISTS `oauth_client_token`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `oauth_client_token` (
  `token_id` varchar(255) DEFAULT NULL,
  `token` blob,
  `authentication_id` varchar(255) DEFAULT NULL,
  `user_name` varchar(255) DEFAULT NULL,
  `client_id` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `oauth_code`
--

DROP TABLE IF EXISTS `oauth_code`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `oauth_code` (
  `code` varchar(255) DEFAULT NULL,
  `authentication` blob
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `oauth_refresh_token`
--

DROP TABLE IF EXISTS `oauth_refresh_token`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `oauth_refresh_token` (
  `token_id` varchar(255) DEFAULT NULL,
  `token` blob,
  `authentication` blob
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_blob_triggers`
--

DROP TABLE IF EXISTS `qrtz_blob_triggers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_blob_triggers` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `trigger_name` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_name鐨勫閿?,
  `trigger_group` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_group鐨勫閿?,
  `blob_data` blob COMMENT '瀛樻斁鎸佷箙鍖朤rigger瀵硅薄',
  PRIMARY KEY (`sched_name`,`trigger_name`,`trigger_group`) USING BTREE,
  CONSTRAINT `QRTZ_BLOB_TRIGGERS_ibfk_1` FOREIGN KEY (`sched_name`, `trigger_name`, `trigger_group`) REFERENCES `qrtz_triggers` (`sched_name`, `trigger_name`, `trigger_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='Blob绫诲瀷鐨勮Е鍙戝櫒琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_calendars`
--

DROP TABLE IF EXISTS `qrtz_calendars`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_calendars` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `calendar_name` varchar(200) NOT NULL COMMENT '鏃ュ巻鍚嶇О',
  `calendar` blob NOT NULL COMMENT '瀛樻斁鎸佷箙鍖朿alendar瀵硅薄',
  PRIMARY KEY (`sched_name`,`calendar_name`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鏃ュ巻淇℃伅琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_cron_triggers`
--

DROP TABLE IF EXISTS `qrtz_cron_triggers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_cron_triggers` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `trigger_name` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_name鐨勫閿?,
  `trigger_group` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_group鐨勫閿?,
  `cron_expression` varchar(200) NOT NULL COMMENT 'cron琛ㄨ揪寮?,
  `time_zone_id` varchar(80) DEFAULT NULL COMMENT '鏃跺尯',
  PRIMARY KEY (`sched_name`,`trigger_name`,`trigger_group`) USING BTREE,
  CONSTRAINT `QRTZ_CRON_TRIGGERS_ibfk_1` FOREIGN KEY (`sched_name`, `trigger_name`, `trigger_group`) REFERENCES `qrtz_triggers` (`sched_name`, `trigger_name`, `trigger_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='Cron绫诲瀷鐨勮Е鍙戝櫒琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_fired_triggers`
--

DROP TABLE IF EXISTS `qrtz_fired_triggers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_fired_triggers` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `entry_id` varchar(95) NOT NULL COMMENT '璋冨害鍣ㄥ疄渚媔d',
  `trigger_name` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_name鐨勫閿?,
  `trigger_group` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_group鐨勫閿?,
  `instance_name` varchar(200) NOT NULL COMMENT '璋冨害鍣ㄥ疄渚嬪悕',
  `fired_time` bigint NOT NULL COMMENT '瑙﹀彂鐨勬椂闂?,
  `sched_time` bigint NOT NULL COMMENT '瀹氭椂鍣ㄥ埗瀹氱殑鏃堕棿',
  `priority` int NOT NULL COMMENT '浼樺厛绾?,
  `state` varchar(16) NOT NULL COMMENT '鐘舵€?,
  `job_name` varchar(200) DEFAULT NULL COMMENT '浠诲姟鍚嶇О',
  `job_group` varchar(200) DEFAULT NULL COMMENT '浠诲姟缁勫悕',
  `is_nonconcurrent` varchar(1) DEFAULT NULL COMMENT '鏄惁骞跺彂',
  `requests_recovery` varchar(1) DEFAULT NULL COMMENT '鏄惁鎺ュ彈鎭㈠鎵ц',
  PRIMARY KEY (`sched_name`,`entry_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='宸茶Е鍙戠殑瑙﹀彂鍣ㄨ〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_job_details`
--

DROP TABLE IF EXISTS `qrtz_job_details`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_job_details` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `job_name` varchar(200) NOT NULL COMMENT '浠诲姟鍚嶇О',
  `job_group` varchar(200) NOT NULL COMMENT '浠诲姟缁勫悕',
  `description` varchar(250) DEFAULT NULL COMMENT '鐩稿叧浠嬬粛',
  `job_class_name` varchar(250) NOT NULL COMMENT '鎵ц浠诲姟绫诲悕绉?,
  `is_durable` varchar(1) NOT NULL COMMENT '鏄惁鎸佷箙鍖?,
  `is_nonconcurrent` varchar(1) NOT NULL COMMENT '鏄惁骞跺彂',
  `is_update_data` varchar(1) NOT NULL COMMENT '鏄惁鏇存柊鏁版嵁',
  `requests_recovery` varchar(1) NOT NULL COMMENT '鏄惁鎺ュ彈鎭㈠鎵ц',
  `job_data` blob COMMENT '瀛樻斁鎸佷箙鍖杍ob瀵硅薄',
  PRIMARY KEY (`sched_name`,`job_name`,`job_group`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='浠诲姟璇︾粏淇℃伅琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_locks`
--

DROP TABLE IF EXISTS `qrtz_locks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_locks` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `lock_name` varchar(40) NOT NULL COMMENT '鎮茶閿佸悕绉?,
  PRIMARY KEY (`sched_name`,`lock_name`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='瀛樺偍鐨勬偛瑙傞攣淇℃伅琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_paused_trigger_grps`
--

DROP TABLE IF EXISTS `qrtz_paused_trigger_grps`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_paused_trigger_grps` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `trigger_group` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_group鐨勫閿?,
  PRIMARY KEY (`sched_name`,`trigger_group`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鏆傚仠鐨勮Е鍙戝櫒琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_scheduler_state`
--

DROP TABLE IF EXISTS `qrtz_scheduler_state`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_scheduler_state` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `instance_name` varchar(200) NOT NULL COMMENT '瀹炰緥鍚嶇О',
  `last_checkin_time` bigint NOT NULL COMMENT '涓婃妫€鏌ユ椂闂?,
  `checkin_interval` bigint NOT NULL COMMENT '妫€鏌ラ棿闅旀椂闂?,
  PRIMARY KEY (`sched_name`,`instance_name`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='璋冨害鍣ㄧ姸鎬佽〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_simple_triggers`
--

DROP TABLE IF EXISTS `qrtz_simple_triggers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_simple_triggers` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `trigger_name` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_name鐨勫閿?,
  `trigger_group` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_group鐨勫閿?,
  `repeat_count` bigint NOT NULL COMMENT '閲嶅鐨勬鏁扮粺璁?,
  `repeat_interval` bigint NOT NULL COMMENT '閲嶅鐨勯棿闅旀椂闂?,
  `times_triggered` bigint NOT NULL COMMENT '宸茬粡瑙﹀彂鐨勬鏁?,
  PRIMARY KEY (`sched_name`,`trigger_name`,`trigger_group`) USING BTREE,
  CONSTRAINT `QRTZ_SIMPLE_TRIGGERS_ibfk_1` FOREIGN KEY (`sched_name`, `trigger_name`, `trigger_group`) REFERENCES `qrtz_triggers` (`sched_name`, `trigger_name`, `trigger_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='绠€鍗曡Е鍙戝櫒鐨勪俊鎭〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_simprop_triggers`
--

DROP TABLE IF EXISTS `qrtz_simprop_triggers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_simprop_triggers` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `trigger_name` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_name鐨勫閿?,
  `trigger_group` varchar(200) NOT NULL COMMENT 'qrtz_triggers琛╰rigger_group鐨勫閿?,
  `str_prop_1` varchar(512) DEFAULT NULL COMMENT 'String绫诲瀷鐨則rigger鐨勭涓€涓弬鏁?,
  `str_prop_2` varchar(512) DEFAULT NULL COMMENT 'String绫诲瀷鐨則rigger鐨勭浜屼釜鍙傛暟',
  `str_prop_3` varchar(512) DEFAULT NULL COMMENT 'String绫诲瀷鐨則rigger鐨勭涓変釜鍙傛暟',
  `int_prop_1` int DEFAULT NULL COMMENT 'int绫诲瀷鐨則rigger鐨勭涓€涓弬鏁?,
  `int_prop_2` int DEFAULT NULL COMMENT 'int绫诲瀷鐨則rigger鐨勭浜屼釜鍙傛暟',
  `long_prop_1` bigint DEFAULT NULL COMMENT 'long绫诲瀷鐨則rigger鐨勭涓€涓弬鏁?,
  `long_prop_2` bigint DEFAULT NULL COMMENT 'long绫诲瀷鐨則rigger鐨勭浜屼釜鍙傛暟',
  `dec_prop_1` decimal(13,4) DEFAULT NULL COMMENT 'decimal绫诲瀷鐨則rigger鐨勭涓€涓弬鏁?,
  `dec_prop_2` decimal(13,4) DEFAULT NULL COMMENT 'decimal绫诲瀷鐨則rigger鐨勭浜屼釜鍙傛暟',
  `bool_prop_1` varchar(1) DEFAULT NULL COMMENT 'Boolean绫诲瀷鐨則rigger鐨勭涓€涓弬鏁?,
  `bool_prop_2` varchar(1) DEFAULT NULL COMMENT 'Boolean绫诲瀷鐨則rigger鐨勭浜屼釜鍙傛暟',
  PRIMARY KEY (`sched_name`,`trigger_name`,`trigger_group`) USING BTREE,
  CONSTRAINT `QRTZ_SIMPROP_TRIGGERS_ibfk_1` FOREIGN KEY (`sched_name`, `trigger_name`, `trigger_group`) REFERENCES `qrtz_triggers` (`sched_name`, `trigger_name`, `trigger_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鍚屾鏈哄埗鐨勮閿佽〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `qrtz_triggers`
--

DROP TABLE IF EXISTS `qrtz_triggers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `qrtz_triggers` (
  `sched_name` varchar(120) NOT NULL COMMENT '璋冨害鍚嶇О',
  `trigger_name` varchar(200) NOT NULL COMMENT '瑙﹀彂鍣ㄧ殑鍚嶅瓧',
  `trigger_group` varchar(200) NOT NULL COMMENT '瑙﹀彂鍣ㄦ墍灞炵粍鐨勫悕瀛?,
  `job_name` varchar(200) NOT NULL COMMENT 'qrtz_job_details琛╦ob_name鐨勫閿?,
  `job_group` varchar(200) NOT NULL COMMENT 'qrtz_job_details琛╦ob_group鐨勫閿?,
  `description` varchar(250) DEFAULT NULL COMMENT '鐩稿叧浠嬬粛',
  `next_fire_time` bigint DEFAULT NULL COMMENT '涓婁竴娆¤Е鍙戞椂闂达紙姣锛?,
  `prev_fire_time` bigint DEFAULT NULL COMMENT '涓嬩竴娆¤Е鍙戞椂闂达紙榛樿涓?1琛ㄧず涓嶈Е鍙戯級',
  `priority` int DEFAULT NULL COMMENT '浼樺厛绾?,
  `trigger_state` varchar(16) NOT NULL COMMENT '瑙﹀彂鍣ㄧ姸鎬?,
  `trigger_type` varchar(8) NOT NULL COMMENT '瑙﹀彂鍣ㄧ殑绫诲瀷',
  `start_time` bigint NOT NULL COMMENT '寮€濮嬫椂闂?,
  `end_time` bigint DEFAULT NULL COMMENT '缁撴潫鏃堕棿',
  `calendar_name` varchar(200) DEFAULT NULL COMMENT '鏃ョ▼琛ㄥ悕绉?,
  `misfire_instr` smallint DEFAULT NULL COMMENT '琛ュ伩鎵ц鐨勭瓥鐣?,
  `job_data` blob COMMENT '瀛樻斁鎸佷箙鍖杍ob瀵硅薄',
  PRIMARY KEY (`sched_name`,`trigger_name`,`trigger_group`) USING BTREE,
  KEY `sched_name` (`sched_name`,`job_name`,`job_group`) USING BTREE,
  CONSTRAINT `QRTZ_TRIGGERS_ibfk_1` FOREIGN KEY (`sched_name`, `job_name`, `job_group`) REFERENCES `qrtz_job_details` (`sched_name`, `job_name`, `job_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='瑙﹀彂鍣ㄨ缁嗕俊鎭〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sip_config`
--

DROP TABLE IF EXISTS `sip_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sip_config` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '閰嶇疆ID',
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `product_id` bigint NOT NULL COMMENT '浜у搧ID',
  `product_name` varchar(64) NOT NULL DEFAULT '' COMMENT '浜у搧鍚嶇О',
  `enabled` tinyint(1) DEFAULT NULL COMMENT '浣胯兘寮€鍏?,
  `isdefault` tinyint(1) DEFAULT NULL COMMENT '绯荤粺榛樿閰嶇疆',
  `seniorSdp` tinyint(1) DEFAULT NULL COMMENT '鎷撳睍sdp',
  `domain` varchar(10) NOT NULL DEFAULT '' COMMENT '鏈嶅姟鍣ㄥ煙',
  `server_sipid` varchar(20) NOT NULL DEFAULT '' COMMENT '鏈嶅姟鍣╯ipid',
  `password` varchar(20) NOT NULL DEFAULT '' COMMENT 'sip璁よ瘉瀵嗙爜',
  `ip` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT 'sip鎺ュ叆IP',
  `port` bigint DEFAULT NULL COMMENT 'sip鎺ュ叆绔彛鍙?,
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) NOT NULL DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime NOT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=40 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='sip绯荤粺閰嶇疆';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sip_device`
--

DROP TABLE IF EXISTS `sip_device`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sip_device` (
  `device_id` bigint NOT NULL AUTO_INCREMENT COMMENT '璁惧ID',
  `product_id` bigint NOT NULL DEFAULT '0' COMMENT '浜у搧ID',
  `product_name` varchar(64) NOT NULL DEFAULT '' COMMENT '浜у搧鍚嶇О',
  `device_sip_id` varchar(64) NOT NULL COMMENT '璁惧SipID',
  `device_name` varchar(64) NOT NULL DEFAULT '' COMMENT '璁惧鍚嶇О',
  `manufacturer` varchar(64) NOT NULL DEFAULT '' COMMENT '鍘傚晢鍚嶇О',
  `model` varchar(64) NOT NULL DEFAULT '' COMMENT '浜у搧鍨嬪彿',
  `firmware` varchar(64) NOT NULL DEFAULT '' COMMENT '鍥轰欢鐗堟湰',
  `transport` varchar(64) NOT NULL DEFAULT 'UDP' COMMENT '浼犺緭妯″紡',
  `streamMode` varchar(64) NOT NULL DEFAULT 'UDP' COMMENT '娴佹ā寮?,
  `online` varchar(64) NOT NULL DEFAULT '' COMMENT '鍦ㄧ嚎鐘舵€?,
  `registerTime` datetime NOT NULL COMMENT '娉ㄥ唽鏃堕棿',
  `lastConnectTime` datetime DEFAULT NULL COMMENT '鏈€鍚庝笂绾挎椂闂?,
  `active_time` datetime DEFAULT NULL COMMENT '婵€娲绘椂闂?,
  `ip` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '璁惧鍏ョ綉IP',
  `port` bigint DEFAULT NULL COMMENT '璁惧鎺ュ叆绔彛鍙?,
  `hostAddress` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '璁惧鍦板潃',
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`device_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='鐩戞帶璁惧';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sip_device_channel`
--

DROP TABLE IF EXISTS `sip_device_channel`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sip_device_channel` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT 'ID',
  `tenant_id` bigint NOT NULL COMMENT '绉熸埛ID',
  `tenant_name` varchar(30) NOT NULL DEFAULT '' COMMENT '绉熸埛鍚嶇О',
  `product_id` bigint NOT NULL DEFAULT '0' COMMENT '浜у搧ID',
  `product_name` varchar(64) NOT NULL DEFAULT '' COMMENT '浜у搧鍚嶇О',
  `user_id` bigint NOT NULL DEFAULT '0' COMMENT '浜у搧ID',
  `user_name` varchar(64) NOT NULL DEFAULT '' COMMENT '浜у搧鍚嶇О',
  `device_sip_id` varchar(64) NOT NULL COMMENT '璁惧SipID',
  `channel_sip_id` varchar(64) NOT NULL COMMENT '閫氶亾SipID',
  `channel_name` varchar(64) NOT NULL DEFAULT '' COMMENT '閫氶亾鍚嶇О',
  `register_time` datetime DEFAULT NULL COMMENT '娉ㄥ唽鏃堕棿',
  `device_type` varchar(64) DEFAULT '' COMMENT '璁惧绫诲瀷',
  `channel_type` varchar(64) DEFAULT '' COMMENT '閫氶亾绫诲瀷',
  `cityCode` varchar(64) NOT NULL DEFAULT '' COMMENT '鍩庡競缂栫爜',
  `civilCode` varchar(64) NOT NULL DEFAULT '' COMMENT '琛屾斂鍖哄煙',
  `manufacture` varchar(64) NOT NULL DEFAULT '' COMMENT '鍘傚晢鍚嶇О',
  `model` varchar(64) NOT NULL DEFAULT '' COMMENT '浜у搧鍨嬪彿',
  `owner` varchar(64) NOT NULL DEFAULT '' COMMENT '璁惧褰掑睘',
  `block` varchar(64) NOT NULL DEFAULT '' COMMENT '璀﹀尯',
  `address` varchar(64) NOT NULL DEFAULT '' COMMENT '瀹夎鍦板潃',
  `parentId` varchar(64) NOT NULL DEFAULT '' COMMENT '鐖剁骇id',
  `ipAddress` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT '' COMMENT '璁惧鍏ョ綉IP',
  `port` bigint DEFAULT '0' COMMENT '璁惧鎺ュ叆绔彛鍙?,
  `password` varchar(64) NOT NULL DEFAULT '' COMMENT '瀵嗙爜',
  `PTZType` bigint NOT NULL DEFAULT '0' COMMENT 'PTZ绫诲瀷',
  `PTZTypeText` varchar(64) NOT NULL DEFAULT '' COMMENT 'PTZ绫诲瀷鎻忚堪瀛楃涓?,
  `status` tinyint(1) NOT NULL DEFAULT '1' COMMENT '璁惧鐘舵€侊紙1-鏈縺娲伙紝2-绂佺敤锛?-鍦ㄧ嚎锛?-绂荤嚎锛?,
  `longitude` double(11,6) DEFAULT NULL COMMENT '璁惧缁忓害',
  `latitude` double(11,6) DEFAULT NULL COMMENT '璁惧绾害',
  `streamId` varchar(64) NOT NULL DEFAULT '' COMMENT '娴佸獟浣揑D',
  `subCount` bigint NOT NULL DEFAULT '0' COMMENT '瀛愯澶囨暟',
  `parental` tinyint(1) NOT NULL DEFAULT '1' COMMENT '鏄惁鏈夊瓙璁惧锛?-鏈? 0-娌℃湁锛?,
  `hasAudio` tinyint(1) NOT NULL DEFAULT '1' COMMENT '鏄惁鍚湁闊抽锛?-鏈? 0-娌℃湁锛?,
  `del_flag` char(1) NOT NULL DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) NOT NULL DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime NOT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`id`,`device_sip_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=94 DEFAULT CHARSET=utf8mb3 ROW_FORMAT=DYNAMIC COMMENT='鐩戞帶璁惧閫氶亾淇℃伅';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_auth_user`
--

DROP TABLE IF EXISTS `sys_auth_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_auth_user` (
  `auth_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鎺堟潈ID',
  `uuid` varchar(500) NOT NULL COMMENT '绗笁鏂瑰钩鍙扮敤鎴峰敮涓€ID',
  `user_id` bigint NOT NULL COMMENT '绯荤粺鐢ㄦ埛ID',
  `login_name` varchar(30) NOT NULL COMMENT '鐧诲綍璐﹀彿',
  `user_name` varchar(30) DEFAULT '' COMMENT '鐢ㄦ埛鏄电О',
  `avatar` varchar(500) DEFAULT '' COMMENT '澶村儚鍦板潃',
  `email` varchar(255) DEFAULT '' COMMENT '鐢ㄦ埛閭',
  `source` varchar(255) DEFAULT '' COMMENT '鐢ㄦ埛鏉ユ簮',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  PRIMARY KEY (`auth_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='绗笁鏂规巿鏉冭〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_company`
--

DROP TABLE IF EXISTS `sys_company`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_company` (
  `company_id` bigint NOT NULL AUTO_INCREMENT COMMENT '氓鈥βヂ徛窱D',
  `company_name` varchar(100) DEFAULT '' COMMENT '氓鈥βヂ徛该モ€β?,
  `company_short_name` varchar(50) DEFAULT '' COMMENT '氓鈥βヂ徛该偓莽搂掳',
  `company_code` varchar(50) DEFAULT '' COMMENT '氓鈥βヂ徛该尖€撁犅?,
  `industry_type` varchar(50) DEFAULT '' COMMENT '忙鈥扳偓氓卤啪猫隆艗盲赂拧',
  `company_logo` varchar(255) DEFAULT '' COMMENT '氓鈥βヂ徛窵ogo',
  `legal_person` varchar(50) DEFAULT '' COMMENT '忙鲁鈥⒚ぢ郝好ぢ宦Ｃ÷?,
  `credit_code` varchar(100) DEFAULT '' COMMENT '莽禄鸥盲赂鈧ぢ久ぢ寂∶ぢ柯∶р€澛ぢ宦Ｃ犅?,
  `business_license` varchar(255) DEFAULT '' COMMENT '猫聬楼盲赂拧忙鈥奥р€β?,
  `contact_person` varchar(50) DEFAULT '' COMMENT '猫聛鈥澝陈幻ぢ郝?,
  `contact_phone` varchar(20) DEFAULT '' COMMENT '猫聛鈥澝陈幻р€澛得?,
  `contact_email` varchar(50) DEFAULT '' COMMENT '猫聛鈥澝陈幻┾€毬?,
  `province` varchar(50) DEFAULT '' COMMENT '莽艙聛',
  `city` varchar(50) DEFAULT '' COMMENT '氓赂鈥?,
  `district` varchar(50) DEFAULT '' COMMENT '氓艗潞/氓沤驴',
  `address` varchar(255) DEFAULT '' COMMENT '猫炉娄莽禄鈥犆ヅ撀懊ヂ濃偓',
  `company_status` char(1) DEFAULT '0' COMMENT '氓鈥βヂ徛该犅睹︹偓聛茂录藛0忙颅拢氓赂赂 1氓聛艙莽鈥澛尖€?,
  `expire_time` datetime DEFAULT NULL COMMENT '猫驴鈥∶ε撆该︹€斅睹┾€斅?,
  `order_num` int DEFAULT '0' COMMENT '忙藴戮莽陇潞茅隆潞氓潞聫',
  `del_flag` char(1) DEFAULT '0' COMMENT '氓藛聽茅鈩⒙っβ犫€∶ヂ库€斆妓?盲禄拢猫隆篓氓颅藴氓艙篓 2盲禄拢猫隆篓氓藛聽茅鈩⒙っ尖€?,
  `create_by` varchar(64) DEFAULT '' COMMENT '氓藛鈥好ヂ宦好ㄢ偓鈥?,
  `create_time` datetime DEFAULT NULL COMMENT '氓藛鈥好ヂ宦好︹€斅睹┾€斅?,
  `update_by` varchar(64) DEFAULT '' COMMENT '忙鈥郝疵︹€撀懊ㄢ偓鈥?,
  `update_time` datetime DEFAULT NULL COMMENT '忙鈥郝疵︹€撀懊︹€斅睹┾€斅?,
  `remark` varchar(500) DEFAULT NULL COMMENT '氓陇鈥∶β陈?,
  PRIMARY KEY (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='氓鈥βヂ徛该ぢ柯∶β伮÷?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_config`
--

DROP TABLE IF EXISTS `sys_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_config` (
  `config_id` int NOT NULL AUTO_INCREMENT COMMENT '鍙傛暟涓婚敭',
  `config_name` varchar(100) DEFAULT '' COMMENT '鍙傛暟鍚嶇О',
  `config_key` varchar(100) DEFAULT '' COMMENT '鍙傛暟閿悕',
  `config_value` varchar(500) DEFAULT '' COMMENT '鍙傛暟閿€?,
  `config_type` char(1) DEFAULT 'N' COMMENT '绯荤粺鍐呯疆锛圷鏄?N鍚︼級',
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`config_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鍙傛暟閰嶇疆琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_dept`
--

DROP TABLE IF EXISTS `sys_dept`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_dept` (
  `dept_id` bigint NOT NULL AUTO_INCREMENT COMMENT '閮ㄩ棬id',
  `parent_id` bigint DEFAULT '0' COMMENT '鐖堕儴闂╥d',
  `ancestors` varchar(50) DEFAULT '' COMMENT '绁栫骇鍒楄〃',
  `dept_name` varchar(30) DEFAULT '' COMMENT '閮ㄩ棬鍚嶇О',
  `order_num` int DEFAULT '0' COMMENT '鏄剧ず椤哄簭',
  `leader` varchar(20) DEFAULT NULL COMMENT '璐熻矗浜?,
  `phone` varchar(11) DEFAULT NULL COMMENT '鑱旂郴鐢佃瘽',
  `email` varchar(50) DEFAULT NULL COMMENT '閭',
  `status` char(1) DEFAULT '0' COMMENT '閮ㄩ棬鐘舵€侊紙0姝ｅ父 1鍋滅敤锛?,
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  PRIMARY KEY (`dept_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=110 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='閮ㄩ棬琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_dict_data`
--

DROP TABLE IF EXISTS `sys_dict_data`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_dict_data` (
  `dict_code` bigint NOT NULL AUTO_INCREMENT COMMENT '瀛楀吀缂栫爜',
  `dict_sort` int DEFAULT '0' COMMENT '瀛楀吀鎺掑簭',
  `dict_label` varchar(100) DEFAULT '' COMMENT '瀛楀吀鏍囩',
  `dict_value` varchar(100) DEFAULT '' COMMENT '瀛楀吀閿€?,
  `dict_type` varchar(100) DEFAULT '' COMMENT '瀛楀吀绫诲瀷',
  `css_class` varchar(100) DEFAULT NULL COMMENT '鏍峰紡灞炴€э紙鍏朵粬鏍峰紡鎵╁睍锛?,
  `list_class` varchar(100) DEFAULT NULL COMMENT '琛ㄦ牸鍥炴樉鏍峰紡',
  `is_default` char(1) DEFAULT 'N' COMMENT '鏄惁榛樿锛圷鏄?N鍚︼級',
  `status` char(1) DEFAULT '0' COMMENT '鐘舵€侊紙0姝ｅ父 1鍋滅敤锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`dict_code`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=210 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='瀛楀吀鏁版嵁琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_dict_type`
--

DROP TABLE IF EXISTS `sys_dict_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_dict_type` (
  `dict_id` bigint NOT NULL AUTO_INCREMENT COMMENT '瀛楀吀涓婚敭',
  `dict_name` varchar(100) DEFAULT '' COMMENT '瀛楀吀鍚嶇О',
  `dict_type` varchar(100) DEFAULT '' COMMENT '瀛楀吀绫诲瀷',
  `status` char(1) DEFAULT '0' COMMENT '鐘舵€侊紙0姝ｅ父 1鍋滅敤锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`dict_id`) USING BTREE,
  UNIQUE KEY `dict_type` (`dict_type`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=129 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='瀛楀吀绫诲瀷琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_job`
--

DROP TABLE IF EXISTS `sys_job`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_job` (
  `job_id` bigint NOT NULL AUTO_INCREMENT COMMENT '浠诲姟ID',
  `job_name` varchar(64) NOT NULL DEFAULT '' COMMENT '浠诲姟鍚嶇О',
  `job_group` varchar(64) NOT NULL DEFAULT 'DEFAULT' COMMENT '浠诲姟缁勫悕',
  `invoke_target` varchar(500) NOT NULL COMMENT '璋冪敤鐩爣瀛楃涓?,
  `cron_expression` varchar(255) DEFAULT '' COMMENT 'cron鎵ц琛ㄨ揪寮?,
  `misfire_policy` varchar(20) DEFAULT '3' COMMENT '璁″垝鎵ц閿欒绛栫暐锛?绔嬪嵆鎵ц 2鎵ц涓€娆?3鏀惧純鎵ц锛?,
  `concurrent` char(1) DEFAULT '1' COMMENT '鏄惁骞跺彂鎵ц锛?鍏佽 1绂佹锛?,
  `status` char(1) DEFAULT '0' COMMENT '鐘舵€侊紙0姝ｅ父 1鏆傚仠锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT '' COMMENT '澶囨敞淇℃伅',
  PRIMARY KEY (`job_id`,`job_name`,`job_group`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='瀹氭椂浠诲姟璋冨害琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_job_log`
--

DROP TABLE IF EXISTS `sys_job_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_job_log` (
  `job_log_id` bigint NOT NULL AUTO_INCREMENT COMMENT '浠诲姟鏃ュ織ID',
  `job_name` varchar(64) NOT NULL COMMENT '浠诲姟鍚嶇О',
  `job_group` varchar(64) NOT NULL COMMENT '浠诲姟缁勫悕',
  `invoke_target` varchar(500) NOT NULL COMMENT '璋冪敤鐩爣瀛楃涓?,
  `job_message` varchar(500) DEFAULT NULL COMMENT '鏃ュ織淇℃伅',
  `status` char(1) DEFAULT '0' COMMENT '鎵ц鐘舵€侊紙0姝ｅ父 1澶辫触锛?,
  `exception_info` varchar(2000) DEFAULT '' COMMENT '寮傚父淇℃伅',
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  PRIMARY KEY (`job_log_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=44 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='瀹氭椂浠诲姟璋冨害鏃ュ織琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_logininfor`
--

DROP TABLE IF EXISTS `sys_logininfor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_logininfor` (
  `info_id` bigint NOT NULL AUTO_INCREMENT COMMENT '璁块棶ID',
  `user_name` varchar(50) DEFAULT '' COMMENT '鐢ㄦ埛璐﹀彿',
  `ipaddr` varchar(128) DEFAULT '' COMMENT '鐧诲綍IP鍦板潃',
  `login_location` varchar(255) DEFAULT '' COMMENT '鐧诲綍鍦扮偣',
  `browser` varchar(50) DEFAULT '' COMMENT '娴忚鍣ㄧ被鍨?,
  `os` varchar(50) DEFAULT '' COMMENT '鎿嶄綔绯荤粺',
  `status` char(1) DEFAULT '0' COMMENT '鐧诲綍鐘舵€侊紙0鎴愬姛 1澶辫触锛?,
  `msg` varchar(255) DEFAULT '' COMMENT '鎻愮ず娑堟伅',
  `login_time` datetime DEFAULT NULL COMMENT '璁块棶鏃堕棿',
  PRIMARY KEY (`info_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=1195 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='绯荤粺璁块棶璁板綍';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_menu`
--

DROP TABLE IF EXISTS `sys_menu`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_menu` (
  `menu_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鑿滃崟ID',
  `menu_name` varchar(50) NOT NULL COMMENT '鑿滃崟鍚嶇О',
  `parent_id` bigint DEFAULT '0' COMMENT '鐖惰彍鍗旾D',
  `order_num` int DEFAULT '0' COMMENT '鏄剧ず椤哄簭',
  `path` varchar(200) DEFAULT '' COMMENT '璺敱鍦板潃',
  `component` varchar(255) DEFAULT NULL COMMENT '缁勪欢璺緞',
  `query` varchar(255) DEFAULT NULL COMMENT '璺敱鍙傛暟',
  `is_frame` int DEFAULT '1' COMMENT '鏄惁涓哄閾撅紙0鏄?1鍚︼級',
  `is_cache` int DEFAULT '0' COMMENT '鏄惁缂撳瓨锛?缂撳瓨 1涓嶇紦瀛橈級',
  `menu_type` char(1) DEFAULT '' COMMENT '鑿滃崟绫诲瀷锛圡鐩綍 C鑿滃崟 F鎸夐挳锛?,
  `visible` char(1) DEFAULT '0' COMMENT '鑿滃崟鐘舵€侊紙0鏄剧ず 1闅愯棌锛?,
  `status` char(1) DEFAULT '0' COMMENT '鑿滃崟鐘舵€侊紙0姝ｅ父 1鍋滅敤锛?,
  `perms` varchar(100) DEFAULT NULL COMMENT '鏉冮檺鏍囪瘑',
  `icon` varchar(100) DEFAULT '#' COMMENT '鑿滃崟鍥炬爣',
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT '' COMMENT '澶囨敞',
  PRIMARY KEY (`menu_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=2513 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鑿滃崟鏉冮檺琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_notice`
--

DROP TABLE IF EXISTS `sys_notice`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_notice` (
  `notice_id` int NOT NULL AUTO_INCREMENT COMMENT '鍏憡ID',
  `notice_title` varchar(50) NOT NULL COMMENT '鍏憡鏍囬',
  `notice_type` char(1) NOT NULL COMMENT '鍏憡绫诲瀷锛?閫氱煡 2鍏憡锛?,
  `notice_content` longblob COMMENT '鍏憡鍐呭',
  `status` char(1) DEFAULT '0' COMMENT '鍏憡鐘舵€侊紙0姝ｅ父 1鍏抽棴锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(255) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`notice_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='閫氱煡鍏憡琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_notice_read`
--

DROP TABLE IF EXISTS `sys_notice_read`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_notice_read` (
  `read_id` bigint NOT NULL AUTO_INCREMENT COMMENT '氓路虏猫炉禄盲赂禄茅鈥澛?,
  `notice_id` int NOT NULL COMMENT '氓鈥βモ€樑爄d',
  `user_id` bigint NOT NULL COMMENT '莽鈥澛λ喡穒d',
  `read_time` datetime NOT NULL COMMENT '茅藴鈥γ幻︹€斅睹┾€斅?,
  PRIMARY KEY (`read_id`),
  UNIQUE KEY `uk_user_notice` (`user_id`,`notice_id`) COMMENT '氓聬艗盲赂鈧р€澛λ喡访ヂ惻捗ぢ糕偓氓鈥βモ€樑犆ヂ徛懊ヂ解€⒚ぢ糕偓忙卢隆'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='氓鈥βモ€樑犆ヂ仿裁幻懊ヂ解€⒚÷?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_oper_log`
--

DROP TABLE IF EXISTS `sys_oper_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_oper_log` (
  `oper_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鏃ュ織涓婚敭',
  `title` varchar(50) DEFAULT '' COMMENT '妯″潡鏍囬',
  `business_type` int DEFAULT '0' COMMENT '涓氬姟绫诲瀷锛?鍏跺畠 1鏂板 2淇敼 3鍒犻櫎锛?,
  `method` varchar(100) DEFAULT '' COMMENT '鏂规硶鍚嶇О',
  `request_method` varchar(10) DEFAULT '' COMMENT '璇锋眰鏂瑰紡',
  `operator_type` int DEFAULT '0' COMMENT '鎿嶄綔绫诲埆锛?鍏跺畠 1鍚庡彴鐢ㄦ埛 2鎵嬫満绔敤鎴凤級',
  `oper_name` varchar(50) DEFAULT '' COMMENT '鎿嶄綔浜哄憳',
  `dept_name` varchar(50) DEFAULT '' COMMENT '閮ㄩ棬鍚嶇О',
  `oper_url` varchar(255) DEFAULT '' COMMENT '璇锋眰URL',
  `oper_ip` varchar(128) DEFAULT '' COMMENT '涓绘満鍦板潃',
  `oper_location` varchar(255) DEFAULT '' COMMENT '鎿嶄綔鍦扮偣',
  `oper_param` varchar(2000) DEFAULT '' COMMENT '璇锋眰鍙傛暟',
  `json_result` varchar(2000) DEFAULT '' COMMENT '杩斿洖鍙傛暟',
  `status` int DEFAULT '0' COMMENT '鎿嶄綔鐘舵€侊紙0姝ｅ父 1寮傚父锛?,
  `error_msg` varchar(2000) DEFAULT '' COMMENT '閿欒娑堟伅',
  `oper_time` datetime DEFAULT NULL COMMENT '鎿嶄綔鏃堕棿',
  PRIMARY KEY (`oper_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=2690 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鎿嶄綔鏃ュ織璁板綍';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_post`
--

DROP TABLE IF EXISTS `sys_post`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_post` (
  `post_id` bigint NOT NULL AUTO_INCREMENT COMMENT '宀椾綅ID',
  `post_code` varchar(64) NOT NULL COMMENT '宀椾綅缂栫爜',
  `post_name` varchar(50) NOT NULL COMMENT '宀椾綅鍚嶇О',
  `post_sort` int NOT NULL COMMENT '鏄剧ず椤哄簭',
  `status` char(1) NOT NULL COMMENT '鐘舵€侊紙0姝ｅ父 1鍋滅敤锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`post_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='宀椾綅淇℃伅琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_project`
--

DROP TABLE IF EXISTS `sys_project`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_project` (
  `project_id` bigint NOT NULL AUTO_INCREMENT COMMENT '茅隆鹿莽鈥郝甀D',
  `company_id` bigint DEFAULT NULL COMMENT '氓鈥βヂ徛窱D',
  `project_name` varchar(100) DEFAULT '' COMMENT '茅隆鹿莽鈥郝ヂ惵嵜?,
  `project_code` varchar(50) DEFAULT '' COMMENT '茅隆鹿莽鈥郝尖€撁犅?,
  `industry_type` varchar(50) DEFAULT '' COMMENT '猫隆艗盲赂拧莽卤禄氓啪鈥?,
  `project_location` varchar(255) DEFAULT '' COMMENT '茅隆鹿莽鈥郝ヅ撀懊р€毬?,
  `project_area` decimal(10,2) DEFAULT NULL COMMENT '茅隆鹿莽鈥郝┞澛⒚?,
  `project_coordinate` varchar(255) DEFAULT '' COMMENT '茅隆鹿莽鈥郝ヂ澛惷β犫€?,
  `project_head` varchar(50) DEFAULT '' COMMENT '茅隆鹿莽鈥郝磁该绰Ｃぢ郝?,
  `start_date` date DEFAULT NULL COMMENT '氓录鈧ヂр€姑︹€斅ッε撆?,
  `end_date` date DEFAULT NULL COMMENT '莽禄鈥溍β澟该︹€斅ッε撆?,
  `status` char(1) DEFAULT '0' COMMENT '茅隆鹿莽鈥郝犅睹︹偓聛茂录藛0忙颅拢氓赂赂 1氓聛艙莽鈥澛尖€?,
  `order_num` int DEFAULT '0' COMMENT '忙藴戮莽陇潞茅隆潞氓潞聫',
  `del_flag` char(1) DEFAULT '0' COMMENT '氓藛聽茅鈩⒙っβ犫€∶ヂ库€斆妓?盲禄拢猫隆篓氓颅藴氓艙篓 2盲禄拢猫隆篓氓藛聽茅鈩⒙っ尖€?,
  `create_by` varchar(64) DEFAULT '' COMMENT '氓藛鈥好ヂ宦好ㄢ偓鈥?,
  `create_time` datetime DEFAULT NULL COMMENT '氓藛鈥好ヂ宦好︹€斅睹┾€斅?,
  `update_by` varchar(64) DEFAULT '' COMMENT '忙鈥郝疵︹€撀懊ㄢ偓鈥?,
  `update_time` datetime DEFAULT NULL COMMENT '忙鈥郝疵︹€撀懊︹€斅睹┾€斅?,
  `remark` varchar(500) DEFAULT NULL COMMENT '氓陇鈥∶β陈?,
  PRIMARY KEY (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='茅隆鹿莽鈥郝∶愨€犆÷?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_role`
--

DROP TABLE IF EXISTS `sys_role`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_role` (
  `role_id` bigint NOT NULL AUTO_INCREMENT COMMENT '瑙掕壊ID',
  `role_name` varchar(30) NOT NULL COMMENT '瑙掕壊鍚嶇О',
  `role_key` varchar(100) NOT NULL COMMENT '瑙掕壊鏉冮檺瀛楃涓?,
  `role_sort` int NOT NULL COMMENT '鏄剧ず椤哄簭',
  `data_scope` char(1) DEFAULT '1' COMMENT '鏁版嵁鑼冨洿锛?锛氬叏閮ㄦ暟鎹潈闄?2锛氳嚜瀹氭暟鎹潈闄?3锛氭湰閮ㄩ棬鏁版嵁鏉冮檺 4锛氭湰閮ㄩ棬鍙婁互涓嬫暟鎹潈闄愶級',
  `menu_check_strictly` tinyint(1) DEFAULT '1' COMMENT '鑿滃崟鏍戦€夋嫨椤规槸鍚﹀叧鑱旀樉绀?,
  `dept_check_strictly` tinyint(1) DEFAULT '1' COMMENT '閮ㄩ棬鏍戦€夋嫨椤规槸鍚﹀叧鑱旀樉绀?,
  `status` char(1) NOT NULL COMMENT '瑙掕壊鐘舵€侊紙0姝ｅ父 1鍋滅敤锛?,
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`role_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='瑙掕壊淇℃伅琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_role_dept`
--

DROP TABLE IF EXISTS `sys_role_dept`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_role_dept` (
  `role_id` bigint NOT NULL COMMENT '瑙掕壊ID',
  `dept_id` bigint NOT NULL COMMENT '閮ㄩ棬ID',
  PRIMARY KEY (`role_id`,`dept_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='瑙掕壊鍜岄儴闂ㄥ叧鑱旇〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_role_menu`
--

DROP TABLE IF EXISTS `sys_role_menu`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_role_menu` (
  `role_id` bigint NOT NULL COMMENT '瑙掕壊ID',
  `menu_id` bigint NOT NULL COMMENT '鑿滃崟ID',
  PRIMARY KEY (`role_id`,`menu_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='瑙掕壊鍜岃彍鍗曞叧鑱旇〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_user`
--

DROP TABLE IF EXISTS `sys_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_user` (
  `user_id` bigint NOT NULL AUTO_INCREMENT COMMENT '鐢ㄦ埛ID',
  `dept_id` bigint DEFAULT NULL COMMENT '閮ㄩ棬ID',
  `company_id` bigint DEFAULT '0' COMMENT '氓鈥βヂ徛窱D',
  `user_name` varchar(30) NOT NULL COMMENT '鐢ㄦ埛璐﹀彿',
  `nick_name` varchar(30) NOT NULL COMMENT '鐢ㄦ埛鏄电О',
  `user_type` varchar(2) DEFAULT '00' COMMENT '鐢ㄦ埛绫诲瀷锛?0绯荤粺鐢ㄦ埛锛?,
  `email` varchar(50) DEFAULT '' COMMENT '鐢ㄦ埛閭',
  `phonenumber` varchar(11) DEFAULT '' COMMENT '鎵嬫満鍙风爜',
  `sex` char(1) DEFAULT '0' COMMENT '鐢ㄦ埛鎬у埆锛?鐢?1濂?2鏈煡锛?,
  `avatar` varchar(100) DEFAULT '' COMMENT '澶村儚鍦板潃',
  `password` varchar(100) DEFAULT '' COMMENT '瀵嗙爜',
  `status` char(1) DEFAULT '0' COMMENT '甯愬彿鐘舵€侊紙0姝ｅ父 1鍋滅敤锛?,
  `del_flag` char(1) DEFAULT '0' COMMENT '鍒犻櫎鏍囧織锛?浠ｈ〃瀛樺湪 2浠ｈ〃鍒犻櫎锛?,
  `login_ip` varchar(128) DEFAULT '' COMMENT '鏈€鍚庣櫥褰旾P',
  `login_date` datetime DEFAULT NULL COMMENT '鏈€鍚庣櫥褰曟椂闂?,
  `create_by` varchar(64) DEFAULT '' COMMENT '鍒涘缓鑰?,
  `create_time` datetime DEFAULT NULL COMMENT '鍒涘缓鏃堕棿',
  `update_by` varchar(64) DEFAULT '' COMMENT '鏇存柊鑰?,
  `update_time` datetime DEFAULT NULL COMMENT '鏇存柊鏃堕棿',
  `remark` varchar(500) DEFAULT NULL COMMENT '澶囨敞',
  PRIMARY KEY (`user_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鐢ㄦ埛淇℃伅琛?;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_user_post`
--

DROP TABLE IF EXISTS `sys_user_post`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_user_post` (
  `user_id` bigint NOT NULL COMMENT '鐢ㄦ埛ID',
  `post_id` bigint NOT NULL COMMENT '宀椾綅ID',
  PRIMARY KEY (`user_id`,`post_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鐢ㄦ埛涓庡矖浣嶅叧鑱旇〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sys_user_role`
--

DROP TABLE IF EXISTS `sys_user_role`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_user_role` (
  `user_id` bigint NOT NULL COMMENT '鐢ㄦ埛ID',
  `role_id` bigint NOT NULL COMMENT '瑙掕壊ID',
  PRIMARY KEY (`user_id`,`role_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='鐢ㄦ埛鍜岃鑹插叧鑱旇〃';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `asset_data`
--

DROP TABLE IF EXISTS `asset_data`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `asset_data` (
  `asset_id` bigint NOT NULL AUTO_INCREMENT COMMENT '资产数据 ID',
  `project_id` bigint DEFAULT NULL COMMENT '项目 ID',
  `project_name` varchar(255) DEFAULT NULL COMMENT '项目名称',
  `item_code` varchar(50) DEFAULT NULL COMMENT '项目编码',
  `item_name` varchar(255) DEFAULT NULL COMMENT '项目名称',
  `item_type` char(1) DEFAULT NULL COMMENT '项目类型（0 经营活动 1 投资活动 2 筹资活动）',
  `current_amount` decimal(15,2) DEFAULT NULL COMMENT '本期金额',
  `previous_amount` decimal(15,2) DEFAULT NULL COMMENT '上期金额',
  `year_accumulated` decimal(15,2) DEFAULT NULL COMMENT '本年累计',
  `parent_id` bigint DEFAULT NULL COMMENT '父项目 ID（用于小计项目）',
  `sort_order` int DEFAULT NULL COMMENT '排序',
  `report_date` date DEFAULT NULL COMMENT '报表日期',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '企业 ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0 代表存在 2 代表删除）',
  `create_by` varchar(64) DEFAULT '' COMMENT '创建者',
  `create_time` datetime DEFAULT NULL COMMENT '创建时间',
  `update_by` varchar(64) DEFAULT '' COMMENT '更新者',
  `update_time` datetime DEFAULT NULL COMMENT '更新时间',
  PRIMARY KEY (`asset_id`),
  KEY `idx_project_id` (`project_id`),
  KEY `idx_company_id` (`company_id`),
  KEY `idx_report_date` (`report_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='资产数据表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `asset_project`
--

DROP TABLE IF EXISTS `asset_project`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `asset_project` (
  `project_id` bigint NOT NULL AUTO_INCREMENT COMMENT '项目 ID',
  `project_code` varchar(50) DEFAULT NULL COMMENT '项目编码',
  `project_name` varchar(255) DEFAULT NULL COMMENT '项目名称',
  `project_type` char(1) DEFAULT NULL COMMENT '项目类型（0 经营活动 1 投资活动 2 筹资活动）',
  `parent_id` bigint DEFAULT NULL COMMENT '父项目 ID（用于小计项目）',
  `sort_order` int DEFAULT NULL COMMENT '排序',
  `status` char(1) DEFAULT '0' COMMENT '状态（0 正常 1 停用）',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `company_id` bigint DEFAULT NULL COMMENT '企业 ID',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0 代表存在 2 代表删除）',
  `create_by` varchar(64) DEFAULT '' COMMENT '创建者',
  `create_time` datetime DEFAULT NULL COMMENT '创建时间',
  `update_by` varchar(64) DEFAULT '' COMMENT '更新者',
  `update_time` datetime DEFAULT NULL COMMENT '更新时间',
  PRIMARY KEY (`project_id`),
  KEY `idx_parent_id` (`parent_id`),
  KEY `idx_company_id` (`company_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='资产项目表';
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-04-23  7:33:15
