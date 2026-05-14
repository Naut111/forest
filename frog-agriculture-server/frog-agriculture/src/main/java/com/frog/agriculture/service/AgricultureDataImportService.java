package com.frog.agriculture.service;

import java.math.BigDecimal;
import java.util.Date;
import java.util.List;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import com.frog.agriculture.domain.Land;
import com.frog.agriculture.domain.CropBatch;
import com.frog.agriculture.domain.Germplasm;
import com.frog.agriculture.domain.Employee;
import com.frog.agriculture.domain.BatchTask;
import com.frog.agriculture.domain.MaterialInfo;
import com.frog.agriculture.domain.AssetData;
import com.frog.agriculture.domain.AssetProject;
import com.frog.agriculture.domain.Baseinfo;
import com.frog.agriculture.domain.GermplasmIntro;
import com.frog.agriculture.domain.MachineInfo;
import com.frog.agriculture.domain.MachineType;
import com.frog.agriculture.domain.MaterialType;
import com.frog.agriculture.domain.PlantMethod;
import com.frog.agriculture.domain.StandardJob;
import com.frog.agriculture.domain.TaskEmployee;
import com.frog.agriculture.domain.TaskLog;
import com.frog.agriculture.domain.CostEmployee;
import com.frog.agriculture.domain.CostMachine;
import com.frog.agriculture.domain.CostMaterial;
import com.frog.agriculture.domain.TraceCode;
import com.frog.agriculture.domain.TraceRecord;
import com.frog.agriculture.domain.TraceSellpro;
import com.frog.agriculture.domain.TraceShop;
import com.frog.agriculture.domain.TraceStaff;
import com.frog.agriculture.domain.TraceVersion;
import com.frog.agriculture.domain.LandAttachment;
import com.frog.agriculture.service.ILandService;
import com.frog.agriculture.service.ICropBatchService;
import com.frog.agriculture.service.IGermplasmService;
import com.frog.agriculture.service.IEmployeeService;
import com.frog.agriculture.service.IBatchTaskService;
import com.frog.agriculture.service.IMaterialInfoService;
import com.frog.agriculture.service.IAssetDataService;
import com.frog.agriculture.service.IAssetProjectService;
import com.frog.agriculture.service.IBaseinfoService;
import com.frog.agriculture.service.IGermplasmIntroService;
import com.frog.agriculture.service.IMachineInfoService;
import com.frog.agriculture.service.IMachineTypeService;
import com.frog.agriculture.service.IMaterialTypeService;
import com.frog.agriculture.service.IPlantMethodService;
import com.frog.agriculture.service.IStandardJobService;
import com.frog.agriculture.service.ITaskEmployeeService;
import com.frog.agriculture.service.ITaskLogService;
import com.frog.agriculture.service.ICostEmployeeService;
import com.frog.agriculture.service.ICostMachineService;
import com.frog.agriculture.service.ICostMaterialService;
import com.frog.agriculture.service.ITraceCodeService;
import com.frog.agriculture.service.ITraceRecordService;
import com.frog.agriculture.service.ITraceSellproService;
import com.frog.agriculture.service.ITraceShopService;
import com.frog.agriculture.service.ITraceStaffService;
import com.frog.agriculture.service.ITraceVersionService;
import com.frog.agriculture.service.ILandAttachmentService;
import com.frog.agriculture.domain.ForestLandClearing;
import com.frog.agriculture.domain.ForestSitePreparation;
import com.frog.agriculture.domain.ForestPlanting;
import com.frog.agriculture.domain.ForestAfforestationPlan;
import com.frog.agriculture.domain.ForestTendingFertilization;
import com.frog.agriculture.domain.ForestWeedingBrush;
import com.frog.agriculture.domain.ForestPestControl;
import com.frog.agriculture.domain.ForestPruning;
import com.frog.agriculture.domain.ForestSurvivalCheck;
import com.frog.agriculture.domain.ForestGrowthMeasurement;
import com.frog.agriculture.domain.ForestCanopySurvey;
import com.frog.agriculture.domain.ForestVolumeEstimation;
import com.frog.agriculture.domain.ForestHarvestRecord;
import com.frog.agriculture.domain.ForestTimberScaling;
import com.frog.agriculture.service.IForestLandClearingService;
import com.frog.agriculture.service.IForestSitePreparationService;
import com.frog.agriculture.service.IForestPlantingService;
import com.frog.agriculture.service.IForestAfforestationPlanService;
import com.frog.agriculture.service.IForestTendingFertilizationService;
import com.frog.agriculture.service.IForestWeedingBrushService;
import com.frog.agriculture.service.IForestPestControlService;
import com.frog.agriculture.service.IForestPruningService;
import com.frog.agriculture.service.IForestSurvivalCheckService;
import com.frog.agriculture.service.IForestGrowthMeasurementService;
import com.frog.agriculture.service.IForestCanopySurveyService;
import com.frog.agriculture.service.IForestVolumeEstimationService;
import com.frog.agriculture.service.IForestHarvestRecordService;
import com.frog.agriculture.service.IForestTimberScalingService;

/**
 * 林业数据导入路由服务
 * 根据表名动态路由到对应的 Service/Mapper 进行数据写入
 * 覆盖提示词中定义的 41 个林业表
 * 
 * @author frog
 */
@Service
public class AgricultureDataImportService
{
    private static final Logger log = LoggerFactory.getLogger(AgricultureDataImportService.class);

    @Autowired
    private ILandService landService;

    @Autowired
    private ICropBatchService cropBatchService;

    @Autowired
    private IGermplasmService germplasmService;

    @Autowired
    private IEmployeeService employeeService;

    @Autowired
    private IBatchTaskService batchTaskService;

    @Autowired
    private IMaterialInfoService materialInfoService;

    @Autowired
    private IAssetDataService assetDataService;

    @Autowired
    private IAssetProjectService assetProjectService;

    @Autowired
    private IBaseinfoService baseinfoService;

    @Autowired
    private IGermplasmIntroService germplasmIntroService;

    @Autowired
    private IMachineInfoService machineInfoService;

    @Autowired
    private IMachineTypeService machineTypeService;

    @Autowired
    private IMaterialTypeService materialTypeService;

    @Autowired
    private IPlantMethodService plantMethodService;

    @Autowired
    private IStandardJobService standardJobService;

    @Autowired
    private ITaskEmployeeService taskEmployeeService;

    @Autowired
    private ITaskLogService taskLogService;

    @Autowired
    private ICostEmployeeService costEmployeeService;

    @Autowired
    private ICostMachineService costMachineService;

    @Autowired
    private ICostMaterialService costMaterialService;

    @Autowired
    private ITraceCodeService traceCodeService;

    @Autowired
    private ITraceRecordService traceRecordService;

    @Autowired
    private ITraceSellproService traceSellproService;

    @Autowired
    private ITraceShopService traceShopService;

    @Autowired
    private ITraceStaffService traceStaffService;

    @Autowired
    private ITraceVersionService traceVersionService;

    @Autowired
    private ILandAttachmentService landAttachmentService;

    @Autowired
    private IForestLandClearingService forestLandClearingService;

    @Autowired
    private IForestSitePreparationService forestSitePreparationService;

    @Autowired
    private IForestPlantingService forestPlantingService;

    @Autowired
    private IForestAfforestationPlanService forestAfforestationPlanService;

    @Autowired
    private IForestTendingFertilizationService forestTendingFertilizationService;

    @Autowired
    private IForestWeedingBrushService forestWeedingBrushService;

    @Autowired
    private IForestPestControlService forestPestControlService;

    @Autowired
    private IForestPruningService forestPruningService;

    @Autowired
    private IForestSurvivalCheckService forestSurvivalCheckService;

    @Autowired
    private IForestGrowthMeasurementService forestGrowthMeasurementService;

    @Autowired
    private IForestCanopySurveyService forestCanopySurveyService;

    @Autowired
    private IForestVolumeEstimationService forestVolumeEstimationService;

    @Autowired
    private IForestHarvestRecordService forestHarvestRecordService;

    @Autowired
    private IForestTimberScalingService forestTimberScalingService;

    /**
     * 根据表名批量导入数据
     * 
     * @param tableName 目标表名
     * @param dataList 数据列表
     * @return 导入结果 [成功数, 失败数]
     */
    @Transactional(rollbackFor = Exception.class)
    public int[] importDataByTableName(String tableName, List<Map<String, Object>> dataList)
    {
        int successCount = 0;
        int failCount = 0;

        log.info("开始导入数据，表名: {}, 数据量: {}", tableName, dataList.size());

        switch (tableName)
        {
            // ========== 一、核心农业表（24 个） ==========

            case "agriculture_baseinfo":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        Baseinfo baseinfo = convertToBaseinfo(rowData);
                        baseinfoService.insertBaseinfo(baseinfo);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入基地信息数据失败: {}", rowData, e);
                    }
                }
                break;

            case "agriculture_land":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        Land land = convertToLand(rowData);
                        landService.insertLand(land);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入地块数据失败: {}", rowData, e);
                    }
                }
                break;

            case "agriculture_crop_batch":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        CropBatch cropBatch = convertToCropBatch(rowData);
                        cropBatchService.insertCropBatch(cropBatch);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入作物批次数据失败: {}", rowData, e);
                    }
                }
                break;

            case "agriculture_germplasm":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        Germplasm germplasm = convertToGermplasm(rowData);
                        germplasmService.insertGermplasm(germplasm);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入种质资源数据失败: {}", rowData, e);
                    }
                }
                break;

            case "agriculture_germplasm_intro":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        GermplasmIntro germplasmIntro = convertToGermplasmIntro(rowData);
                        germplasmIntroService.insertGermplasmIntro(germplasmIntro);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入种质介绍数据失败: {}", rowData, e);
                    }
                }
                break;

            case "agriculture_batch_task":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        BatchTask batchTask = convertToBatchTask(rowData);
                        batchTaskService.insertBatchTask(batchTask);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入任务数据失败: {}", rowData, e);
                    }
                }
                break;

            case "agriculture_employee":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        Employee employee = convertToEmployee(rowData);
                        employeeService.insertEmployee(employee);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入员工数据失败: {}", rowData, e);
                    }
                }
                break;

            case "agriculture_machine_info":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        MachineInfo machineInfo = convertToMachineInfo(rowData);
                        machineInfoService.insertMachineInfo(machineInfo);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入机械信息数据失败: {}", rowData, e);
                    }
                }
                break;

            case "agriculture_machine_type":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        MachineType machineType = convertToMachineType(rowData);
                        machineTypeService.insertMachineType(machineType);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入机械类型数据失败: {}", rowData, e);
                    }
                }
                break;

            case "agriculture_material_info":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        MaterialInfo materialInfo = convertToMaterialInfo(rowData);
                        materialInfoService.insertMaterialInfo(materialInfo);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入物料数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_material_type":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        MaterialType materialType = convertToMaterialType(rowData);
                        materialTypeService.insertMaterialType(materialType);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入物料类型数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_plant_method":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        PlantMethod plantMethod = convertToPlantMethod(rowData);
                        plantMethodService.insertPlantMethod(plantMethod);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入种植方法数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_standard_job":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        StandardJob standardJob = convertToStandardJob(rowData);
                        standardJobService.insertStandardJob(standardJob);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入标准作业数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_task_employee":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        TaskEmployee taskEmployee = convertToTaskEmployee(rowData);
                        taskEmployeeService.insertTaskEmployee(taskEmployee);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入任务人员数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_task_log":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        TaskLog taskLog = convertToTaskLog(rowData);
                        taskLogService.insertTaskLog(taskLog);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入任务日志数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_cost_employee":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        CostEmployee costEmployee = convertToCostEmployee(rowData);
                        costEmployeeService.insertCostEmployee(costEmployee);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入人工成本数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_cost_machine":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        CostMachine costMachine = convertToCostMachine(rowData);
                        costMachineService.insertCostMachine(costMachine);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入机械成本数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_cost_material":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        CostMaterial costMaterial = convertToCostMaterial(rowData);
                        costMaterialService.insertCostMaterial(costMaterial);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入物料成本数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_trace_code":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        TraceCode traceCode = convertToTraceCode(rowData);
                        traceCodeService.insertTraceCode(traceCode);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入溯源码数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_trace_record":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        TraceRecord traceRecord = convertToTraceRecord(rowData);
                        traceRecordService.insertTraceRecord(traceRecord);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入追溯记录数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_trace_sellpro":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        TraceSellpro traceSellpro = convertToTraceSellpro(rowData);
                        traceSellproService.insertTraceSellpro(traceSellpro);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入追溯产品数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_trace_shop":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        TraceShop traceShop = convertToTraceShop(rowData);
                        traceShopService.insertTraceShop(traceShop);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入追溯商店数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_trace_staff":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        TraceStaff traceStaff = convertToTraceStaff(rowData);
                        traceStaffService.insertTraceStaff(traceStaff);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入追溯人员数据失败：{}", rowData, e);
                    }
                }
                break;

            case "agriculture_trace_version":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        TraceVersion traceVersion = convertToTraceVersion(rowData);
                        traceVersionService.insertTraceVersion(traceVersion);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入追溯版本数据失败：{}", rowData, e);
                    }
                }
                break;

            // ========== 二、地块附件表 ==========

            case "land_attachment":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        LandAttachment landAttachment = convertToLandAttachment(rowData);
                        landAttachmentService.insertLandAttachment(landAttachment);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入地块附件数据失败：{}", rowData, e);
                    }
                }
                break;

            // ========== 三、资产管理表（2 个） ==========

            case "asset_data":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        log.info("准备导入资产数据：{}", rowData);
                        AssetData assetData = convertToAssetData(rowData);
                        log.info("转换后的 AssetData: projectId={}, itemName={}, currentAmount={}", 
                            assetData.getProjectId(), assetData.getItemName(), assetData.getCurrentAmount());
                        assetDataService.insertAssetData(assetData);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入资产数据失败：{}", rowData, e);
                    }
                }
                break;

            case "asset_project":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        AssetProject assetProject = convertToAssetProject(rowData);
                        assetProjectService.insertAssetProject(assetProject);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入资产项目失败：{}", rowData, e);
                    }
                }
                break;

            // ========== 五、林业模块表（14 个） ==========

            case "forest_land_clearing":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestLandClearing entity = convertToForestLandClearing(rowData);
                        forestLandClearingService.insertForestLandClearing(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入林地清理数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_site_preparation":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestSitePreparation entity = convertToForestSitePreparation(rowData);
                        forestSitePreparationService.insertForestSitePreparation(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入整地挖穴数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_planting":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestPlanting entity = convertToForestPlanting(rowData);
                        forestPlantingService.insertForestPlanting(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入苗木栽植数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_afforestation_plan":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestAfforestationPlan entity = convertToForestAfforestationPlan(rowData);
                        forestAfforestationPlanService.insertForestAfforestationPlan(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入造林计划数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_tending_fertilization":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestTendingFertilization entity = convertToForestTendingFertilization(rowData);
                        forestTendingFertilizationService.insertForestTendingFertilization(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入抚育施肥数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_weeding_brush":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestWeedingBrush entity = convertToForestWeedingBrush(rowData);
                        forestWeedingBrushService.insertForestWeedingBrush(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入除草割灌数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_pest_control":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestPestControl entity = convertToForestPestControl(rowData);
                        forestPestControlService.insertForestPestControl(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入病虫害防治数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_pruning":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestPruning entity = convertToForestPruning(rowData);
                        forestPruningService.insertForestPruning(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入修枝整形数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_survival_check":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestSurvivalCheck entity = convertToForestSurvivalCheck(rowData);
                        forestSurvivalCheckService.insertForestSurvivalCheck(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入成活率调查数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_growth_measurement":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestGrowthMeasurement entity = convertToForestGrowthMeasurement(rowData);
                        forestGrowthMeasurementService.insertForestGrowthMeasurement(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入生长量测定数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_canopy_survey":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestCanopySurvey entity = convertToForestCanopySurvey(rowData);
                        forestCanopySurveyService.insertForestCanopySurvey(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入郁闭度调查数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_volume_estimation":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestVolumeEstimation entity = convertToForestVolumeEstimation(rowData);
                        forestVolumeEstimationService.insertForestVolumeEstimation(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入蓄积量估算数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_harvest_record":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestHarvestRecord entity = convertToForestHarvestRecord(rowData);
                        forestHarvestRecordService.insertForestHarvestRecord(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入采伐记录数据失败：{}", rowData, e);
                    }
                }
                break;

            case "forest_timber_scaling":
                for (Map<String, Object> rowData : dataList)
                {
                    try
                    {
                        ForestTimberScaling entity = convertToForestTimberScaling(rowData);
                        forestTimberScalingService.insertForestTimberScaling(entity);
                        successCount++;
                    }
                    catch (Exception e)
                    {
                        failCount++;
                        log.error("导入木材检尺数据失败：{}", rowData, e);
                    }
                }
                break;

            default:
                log.warn("不支持的表名：{}", tableName);
                failCount = dataList.size();
                break;
        }

        log.info("数据导入完成，成功: {}, 失败: {}", successCount, failCount);
        return new int[]{successCount, failCount};
    }

    // ================================================================
    //  一、核心农业表 convert 方法（24 个）
    // ================================================================

    /**
     * 将 Map 数据转换为 Baseinfo 对象
     */
    private Baseinfo convertToBaseinfo(Map<String, Object> data)
    {
        Baseinfo baseinfo = new Baseinfo();
        if (data.containsKey("base_id")) baseinfo.setBaseId(convertToLong(data.get("base_id")));
        if (data.containsKey("base_short_name")) baseinfo.setBaseShortName((String) data.get("base_short_name"));
        if (data.containsKey("base_code")) baseinfo.setBaseCode((String) data.get("base_code"));
        if (data.containsKey("base_name")) baseinfo.setBaseName((String) data.get("base_name"));
        if (data.containsKey("base_leader")) baseinfo.setBaseLeader((String) data.get("base_leader"));
        if (data.containsKey("leader_tel")) baseinfo.setLeaderTel((String) data.get("leader_tel"));
        if (data.containsKey("base_address")) baseinfo.setBaseAddress((String) data.get("base_address"));
        if (data.containsKey("base_area")) baseinfo.setBaseArea((String) data.get("base_area"));
        if (data.containsKey("base_altitude")) baseinfo.setBaseAltitude(convertToLong(data.get("base_altitude")));
        if (data.containsKey("base_img")) baseinfo.setBaseImg((String) data.get("base_img"));
        if (data.containsKey("base_des")) baseinfo.setBaseDes((String) data.get("base_des"));
        if (data.containsKey("base_coordinate")) baseinfo.setBaseCoordinate((String) data.get("base_coordinate"));
        if (data.containsKey("status")) baseinfo.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) baseinfo.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) baseinfo.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) baseinfo.setDelFlag((String) data.get("del_flag"));
        else baseinfo.setDelFlag("0");
        return baseinfo;
    }

    /**
     * 将 Map 数据转换为 Land 对象
     */
    private Land convertToLand(Map<String, Object> data)
    {
        Land land = new Land();
        if (data.containsKey("land_id")) land.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) land.setLandName((String) data.get("land_name"));
        if (data.containsKey("land_type")) land.setLandType((String) data.get("land_type"));
        if (data.containsKey("land_area")) land.setLandArea(convertToBigDecimal(data.get("land_area")));
        if (data.containsKey("stroke_weight")) land.setStrokeWeight(convertToInteger(data.get("stroke_weight")));
        if (data.containsKey("stroke_color")) land.setStrokeColor((String) data.get("stroke_color"));
        if (data.containsKey("stroke_opacity")) land.setStrokeOpacity(convertToBigDecimal(data.get("stroke_opacity")));
        if (data.containsKey("land_path")) land.setLandPath((String) data.get("land_path"));
        if (data.containsKey("fill_color")) land.setFillColor((String) data.get("fill_color"));
        if (data.containsKey("fill_opacity")) land.setFillOpacity(convertToBigDecimal(data.get("fill_opacity")));
        if (data.containsKey("current_batch")) land.setCurrentBatch(convertToLong(data.get("current_batch")));
        if (data.containsKey("status")) land.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) land.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) land.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) land.setDelFlag((String) data.get("del_flag"));
        else land.setDelFlag("0");
        return land;
    }

    /**
     * 将 Map 数据转换为 CropBatch 对象
     */
    private CropBatch convertToCropBatch(Map<String, Object> data)
    {
        CropBatch cropBatch = new CropBatch();
        if (data.containsKey("batch_id")) cropBatch.setBatchId(convertToLong(data.get("batch_id")));
        if (data.containsKey("batch_name")) cropBatch.setBatchName((String) data.get("batch_name"));
        if (data.containsKey("germplasm_id")) cropBatch.setGermplasmId(convertToLong(data.get("germplasm_id")));
        if (data.containsKey("land_id")) cropBatch.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("crop_area")) cropBatch.setCropArea(convertToBigDecimal(data.get("crop_area")));
        if (data.containsKey("start_time")) cropBatch.setStartTime(convertToDate(data.get("start_time")));
        if (data.containsKey("batch_head")) cropBatch.setBatchHead(convertToLong(data.get("batch_head")));
        if (data.containsKey("remark")) cropBatch.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) cropBatch.setDelFlag((String) data.get("del_flag"));
        else cropBatch.setDelFlag("0");
        return cropBatch;
    }

    /**
     * 将 Map 数据转换为 Germplasm 对象
     */
    private Germplasm convertToGermplasm(Map<String, Object> data)
    {
        Germplasm germplasm = new Germplasm();
        if (data.containsKey("germplasm_id")) germplasm.setGermplasmId(convertToLong(data.get("germplasm_id")));
        if (data.containsKey("germplasm_name")) germplasm.setGermplasmName((String) data.get("germplasm_name"));
        if (data.containsKey("remark")) germplasm.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) germplasm.setDelFlag((String) data.get("del_flag"));
        else germplasm.setDelFlag("0");
        return germplasm;
    }

    /**
     * 将 Map 数据转换为 GermplasmIntro 对象
     */
    private GermplasmIntro convertToGermplasmIntro(Map<String, Object> data)
    {
        GermplasmIntro intro = new GermplasmIntro();
        if (data.containsKey("intro_id")) intro.setIntroId(convertToLong(data.get("intro_id")));
        if (data.containsKey("germplasm_id")) intro.setGermplasmId(convertToLong(data.get("germplasm_id")));
        if (data.containsKey("intro_name")) intro.setIntroName((String) data.get("intro_name"));
        if (data.containsKey("intro_img")) intro.setIntroImg((String) data.get("intro_img"));
        if (data.containsKey("intro_des")) intro.setIntroDes((String) data.get("intro_des"));
        if (data.containsKey("status")) intro.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) intro.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) intro.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) intro.setDelFlag((String) data.get("del_flag"));
        else intro.setDelFlag("0");
        return intro;
    }

    /**
     * 将 Map 数据转换为 BatchTask 对象
     */
    private BatchTask convertToBatchTask(Map<String, Object> data)
    {
        BatchTask batchTask = new BatchTask();
        if (data.containsKey("task_id")) batchTask.setTaskId(convertToLong(data.get("task_id")));
        if (data.containsKey("batch_id")) batchTask.setBatchId(convertToLong(data.get("batch_id")));
        if (data.containsKey("task_name")) batchTask.setTaskName((String) data.get("task_name"));
        if (data.containsKey("plan_start")) batchTask.setPlanStart(convertToDate(data.get("plan_start")));
        if (data.containsKey("plan_finish")) batchTask.setPlanFinish(convertToDate(data.get("plan_finish")));
        if (data.containsKey("actual_start")) batchTask.setActualStart(convertToDate(data.get("actual_start")));
        if (data.containsKey("actual_finish")) batchTask.setActualFinish(convertToDate(data.get("actual_finish")));
        if (data.containsKey("task_detail")) batchTask.setTaskDetail((String) data.get("task_detail"));
        if (data.containsKey("status")) batchTask.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) batchTask.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) batchTask.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) batchTask.setDelFlag((String) data.get("del_flag"));
        else batchTask.setDelFlag("0");
        return batchTask;
    }

    /**
     * 将 Map 数据转换为 Employee 对象
     */
    private Employee convertToEmployee(Map<String, Object> data)
    {
        Employee employee = new Employee();
        if (data.containsKey("employee_id")) employee.setEmployeeId(convertToLong(data.get("employee_id")));
        if (data.containsKey("employee_name")) employee.setEmployeeName((String) data.get("employee_name"));
        if (data.containsKey("employee_code")) employee.setEmployeeCode((String) data.get("employee_code"));
        if (data.containsKey("employee_type")) employee.setEmployeeType((String) data.get("employee_type"));
        if (data.containsKey("employee_tel")) employee.setEmployeeTel((String) data.get("employee_tel"));
        if (data.containsKey("employee_sex")) employee.setEmployeeSex((String) data.get("employee_sex"));
        if (data.containsKey("employee_address")) employee.setEmployeeAddress((String) data.get("employee_address"));
        if (data.containsKey("status")) employee.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) employee.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) employee.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) employee.setDelFlag((String) data.get("del_flag"));
        else employee.setDelFlag("0");
        return employee;
    }

    /**
     * 将 Map 数据转换为 MachineInfo 对象
     */
    private MachineInfo convertToMachineInfo(Map<String, Object> data)
    {
        MachineInfo info = new MachineInfo();
        if (data.containsKey("machine_id")) info.setMachineId(convertToLong(data.get("machine_id")));
        if (data.containsKey("machine_code")) info.setMachineCode((String) data.get("machine_code"));
        if (data.containsKey("machine_name")) info.setMachineName((String) data.get("machine_name"));
        if (data.containsKey("machine_type_id")) info.setMachineTypeId(convertToLong(data.get("machine_type_id")));
        if (data.containsKey("measure_unit")) info.setMeasureUnit((String) data.get("measure_unit"));
        if (data.containsKey("status")) info.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) info.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) info.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) info.setDelFlag((String) data.get("del_flag"));
        else info.setDelFlag("0");
        return info;
    }

    /**
     * 将 Map 数据转换为 MachineType 对象
     */
    private MachineType convertToMachineType(Map<String, Object> data)
    {
        MachineType type = new MachineType();
        if (data.containsKey("machine_type_id")) type.setMachineTypeId(convertToLong(data.get("machine_type_id")));
        if (data.containsKey("machine_type_name")) type.setMachineTypeName((String) data.get("machine_type_name"));
        if (data.containsKey("status")) type.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) type.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) type.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) type.setDelFlag((String) data.get("del_flag"));
        else type.setDelFlag("0");
        return type;
    }

    /**
     * 将 Map 数据转换为 MaterialInfo 对象
     */
    private MaterialInfo convertToMaterialInfo(Map<String, Object> data)
    {
        MaterialInfo materialInfo = new MaterialInfo();
        if (data.containsKey("material_id")) materialInfo.setMaterialId(convertToLong(data.get("material_id")));
        if (data.containsKey("material_name")) materialInfo.setMaterialName((String) data.get("material_name"));
        if (data.containsKey("material_code")) materialInfo.setMaterialCode((String) data.get("material_code"));
        if (data.containsKey("material_type_id")) materialInfo.setMaterialTypeId(convertToLong(data.get("material_type_id")));
        if (data.containsKey("measure_unit")) materialInfo.setMeasureUnit((String) data.get("measure_unit"));
        if (data.containsKey("status")) materialInfo.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) materialInfo.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) materialInfo.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) materialInfo.setDelFlag((String) data.get("del_flag"));
        else materialInfo.setDelFlag("0");
        return materialInfo;
    }

    /**
     * 将 Map 数据转换为 MaterialType 对象
     */
    private MaterialType convertToMaterialType(Map<String, Object> data)
    {
        MaterialType type = new MaterialType();
        if (data.containsKey("material_type_id")) type.setMaterialTypeId(convertToLong(data.get("material_type_id")));
        if (data.containsKey("material_type_name")) type.setMaterialTypeName((String) data.get("material_type_name"));
        if (data.containsKey("status")) type.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) type.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) type.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) type.setDelFlag((String) data.get("del_flag"));
        else type.setDelFlag("0");
        return type;
    }

    /**
     * 将 Map 数据转换为 PlantMethod 对象
     */
    private PlantMethod convertToPlantMethod(Map<String, Object> data)
    {
        PlantMethod method = new PlantMethod();
        if (data.containsKey("method_id")) method.setMethodId(convertToLong(data.get("method_id")));
        if (data.containsKey("germplasm_id")) method.setGermplasmId(convertToLong(data.get("germplasm_id")));
        if (data.containsKey("method_name")) method.setMethodName((String) data.get("method_name"));
        if (data.containsKey("method_img")) method.setMethodImg((String) data.get("method_img"));
        if (data.containsKey("method_des")) method.setMethodDes((String) data.get("method_des"));
        if (data.containsKey("status")) method.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) method.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) method.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) method.setDelFlag((String) data.get("del_flag"));
        else method.setDelFlag("0");
        return method;
    }

    /**
     * 将 Map 数据转换为 StandardJob 对象
     */
    private StandardJob convertToStandardJob(Map<String, Object> data)
    {
        StandardJob job = new StandardJob();
        if (data.containsKey("job_id")) job.setJobId(convertToLong(data.get("job_id")));
        if (data.containsKey("germplasm_id")) job.setGermplasmId(convertToLong(data.get("germplasm_id")));
        if (data.containsKey("job_name")) job.setJobName((String) data.get("job_name"));
        if (data.containsKey("cycle_unit")) job.setCycleUnit((String) data.get("cycle_unit"));
        if (data.containsKey("job_start")) job.setJobStart(convertToLong(data.get("job_start")));
        if (data.containsKey("job_finish")) job.setJobFinish(convertToLong(data.get("job_finish")));
        if (data.containsKey("status")) job.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) job.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) job.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) job.setDelFlag((String) data.get("del_flag"));
        else job.setDelFlag("0");
        return job;
    }

    /**
     * 将 Map 数据转换为 TaskEmployee 对象
     */
    private TaskEmployee convertToTaskEmployee(Map<String, Object> data)
    {
        TaskEmployee te = new TaskEmployee();
        if (data.containsKey("id")) te.setId(convertToLong(data.get("id")));
        if (data.containsKey("task_id")) te.setTaskId(convertToLong(data.get("task_id")));
        if (data.containsKey("employee_id")) te.setEmployeeId(convertToLong(data.get("employee_id")));
        if (data.containsKey("employee_name")) te.setEmployeeName((String) data.get("employee_name"));
        if (data.containsKey("status")) te.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) te.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("del_flag")) te.setDelFlag((String) data.get("del_flag"));
        else te.setDelFlag("0");
        return te;
    }

    /**
     * 将 Map 数据转换为 TaskLog 对象
     */
    private TaskLog convertToTaskLog(Map<String, Object> data)
    {
        TaskLog log = new TaskLog();
        if (data.containsKey("log_id")) log.setLogId(convertToLong(data.get("log_id")));
        if (data.containsKey("task_id")) log.setTaskId(convertToLong(data.get("task_id")));
        if (data.containsKey("oper_name")) log.setOperName((String) data.get("oper_name"));
        if (data.containsKey("oper_id")) log.setOperId(convertToLong(data.get("oper_id")));
        if (data.containsKey("oper_des")) log.setOperDes((String) data.get("oper_des"));
        if (data.containsKey("status")) log.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) log.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) log.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) log.setDelFlag((String) data.get("del_flag"));
        else log.setDelFlag("0");
        return log;
    }

    /**
     * 将 Map 数据转换为 CostEmployee 对象
     */
    private CostEmployee convertToCostEmployee(Map<String, Object> data)
    {
        CostEmployee ce = new CostEmployee();
        if (data.containsKey("cost_id")) ce.setCostId(convertToLong(data.get("cost_id")));
        if (data.containsKey("task_id")) ce.setTaskId(convertToLong(data.get("task_id")));
        if (data.containsKey("employee_id")) ce.setEmployeeId(convertToLong(data.get("employee_id")));
        if (data.containsKey("working_hours")) ce.setWorkingHours(convertToBigDecimal(data.get("working_hours")));
        if (data.containsKey("working_start")) ce.setWorkingStart(convertToDate(data.get("working_start")));
        if (data.containsKey("working_finish")) ce.setWorkingFinish(convertToDate(data.get("working_finish")));
        if (data.containsKey("status")) ce.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) ce.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) ce.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) ce.setDelFlag((String) data.get("del_flag"));
        else ce.setDelFlag("0");
        return ce;
    }

    /**
     * 将 Map 数据转换为 CostMachine 对象
     */
    private CostMachine convertToCostMachine(Map<String, Object> data)
    {
        CostMachine cm = new CostMachine();
        if (data.containsKey("cost_id")) cm.setCostId(convertToLong(data.get("cost_id")));
        if (data.containsKey("task_id")) cm.setTaskId(convertToLong(data.get("task_id")));
        if (data.containsKey("machine_id")) cm.setMachineId(convertToLong(data.get("machine_id")));
        if (data.containsKey("machine_count")) cm.setMachineCount(convertToLong(data.get("machine_count")));
        if (data.containsKey("working_hours")) cm.setWorkingHours(convertToBigDecimal(data.get("working_hours")));
        if (data.containsKey("working_start")) cm.setWorkingStart(convertToDate(data.get("working_start")));
        if (data.containsKey("working_finish")) cm.setWorkingFinish(convertToDate(data.get("working_finish")));
        if (data.containsKey("status")) cm.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) cm.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) cm.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) cm.setDelFlag((String) data.get("del_flag"));
        else cm.setDelFlag("0");
        return cm;
    }

    /**
     * 将 Map 数据转换为 CostMaterial 对象
     */
    private CostMaterial convertToCostMaterial(Map<String, Object> data)
    {
        CostMaterial cm = new CostMaterial();
        if (data.containsKey("cost_id")) cm.setCostId(convertToLong(data.get("cost_id")));
        if (data.containsKey("task_id")) cm.setTaskId(convertToLong(data.get("task_id")));
        if (data.containsKey("material_id")) cm.setMaterialId(convertToLong(data.get("material_id")));
        if (data.containsKey("material_count")) cm.setMaterialCount(convertToLong(data.get("material_count")));
        if (data.containsKey("measure_unit")) cm.setMeasureUnit((String) data.get("measure_unit"));
        if (data.containsKey("working_start")) cm.setWorkingStart(convertToDate(data.get("working_start")));
        if (data.containsKey("working_finish")) cm.setWorkingFinish(convertToDate(data.get("working_finish")));
        if (data.containsKey("status")) cm.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) cm.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) cm.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) cm.setDelFlag((String) data.get("del_flag"));
        else cm.setDelFlag("0");
        return cm;
    }

    /**
     * 将 Map 数据转换为 TraceCode 对象
     */
    private TraceCode convertToTraceCode(Map<String, Object> data)
    {
        TraceCode tc = new TraceCode();
        if (data.containsKey("code_id")) tc.setCodeId(convertToLong(data.get("code_id")));
        if (data.containsKey("sellpro_id")) tc.setSellproId(convertToLong(data.get("sellpro_id")));
        if (data.containsKey("version_id")) tc.setVersionId(convertToLong(data.get("version_id")));
        if (data.containsKey("trace_code")) tc.setTraceCode((String) data.get("trace_code"));
        if (data.containsKey("trace_url")) tc.setTraceUrl((String) data.get("trace_url"));
        if (data.containsKey("status")) tc.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) tc.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) tc.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) tc.setDelFlag((String) data.get("del_flag"));
        else tc.setDelFlag("0");
        return tc;
    }

    /**
     * 将 Map 数据转换为 TraceRecord 对象
     */
    private TraceRecord convertToTraceRecord(Map<String, Object> data)
    {
        TraceRecord tr = new TraceRecord();
        if (data.containsKey("record_id")) tr.setRecordId(convertToLong(data.get("record_id")));
        if (data.containsKey("sellpro_id")) tr.setSellproId(convertToLong(data.get("sellpro_id")));
        if (data.containsKey("trace_code")) tr.setTraceCode((String) data.get("trace_code"));
        if (data.containsKey("query_date")) tr.setQueryDate(convertToDate(data.get("query_date")));
        if (data.containsKey("query_address")) tr.setQueryAddress((String) data.get("query_address"));
        if (data.containsKey("query_coordinate")) tr.setQueryCoordinate((String) data.get("query_coordinate"));
        if (data.containsKey("query_city")) tr.setQueryCity((String) data.get("query_city"));
        if (data.containsKey("city_code")) tr.setCityCode((String) data.get("city_code"));
        if (data.containsKey("status")) tr.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) tr.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) tr.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) tr.setDelFlag((String) data.get("del_flag"));
        else tr.setDelFlag("0");
        return tr;
    }

    /**
     * 将 Map 数据转换为 TraceSellpro 对象
     */
    private TraceSellpro convertToTraceSellpro(Map<String, Object> data)
    {
        TraceSellpro ts = new TraceSellpro();
        if (data.containsKey("sellpro_id")) ts.setSellproId(convertToLong(data.get("sellpro_id")));
        if (data.containsKey("sellpro_name")) ts.setSellproName((String) data.get("sellpro_name"));
        if (data.containsKey("sellpro_area")) ts.setSellproArea((String) data.get("sellpro_area"));
        if (data.containsKey("sellpro_weight")) ts.setSellproWeight((String) data.get("sellpro_weight"));
        if (data.containsKey("sellpro_guige")) ts.setSellproGuige((String) data.get("sellpro_guige"));
        if (data.containsKey("sellpro_img")) ts.setSellproImg((String) data.get("sellpro_img"));
        if (data.containsKey("germplasm_id")) ts.setGermplasmId((String) data.get("germplasm_id"));
        if (data.containsKey("batch_id")) ts.setBatchId((String) data.get("batch_id"));
        if (data.containsKey("land_id")) ts.setLandId((String) data.get("land_id"));
        if (data.containsKey("device_id")) ts.setDeviceId((String) data.get("device_id"));
        if (data.containsKey("camera_id")) ts.setCameraId((String) data.get("camera_id"));
        if (data.containsKey("staff_id")) ts.setStaffId((String) data.get("staff_id"));
        if (data.containsKey("shop_id")) ts.setShopId((String) data.get("shop_id"));
        if (data.containsKey("h5_url")) ts.setH5Url((String) data.get("h5_url"));
        if (data.containsKey("status")) ts.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) ts.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) ts.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) ts.setDelFlag((String) data.get("del_flag"));
        else ts.setDelFlag("0");
        return ts;
    }

    /**
     * 将 Map 数据转换为 TraceShop 对象
     */
    private TraceShop convertToTraceShop(Map<String, Object> data)
    {
        TraceShop ts = new TraceShop();
        if (data.containsKey("shop_id")) ts.setShopId(convertToLong(data.get("shop_id")));
        if (data.containsKey("shop_name")) ts.setShopName((String) data.get("shop_name"));
        if (data.containsKey("shop_type")) ts.setShopType((String) data.get("shop_type"));
        if (data.containsKey("shop_img")) ts.setShopImg((String) data.get("shop_img"));
        if (data.containsKey("shop_address")) ts.setShopAddress((String) data.get("shop_address"));
        if (data.containsKey("shop_coordinate")) ts.setShopCoordinate((String) data.get("shop_coordinate"));
        if (data.containsKey("shop_contacts")) ts.setShopContacts((String) data.get("shop_contacts"));
        if (data.containsKey("shop_tel")) ts.setShopTel((String) data.get("shop_tel"));
        if (data.containsKey("shop_url")) ts.setShopUrl((String) data.get("shop_url"));
        if (data.containsKey("shop_des")) ts.setShopDes((String) data.get("shop_des"));
        if (data.containsKey("status")) ts.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) ts.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) ts.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) ts.setDelFlag((String) data.get("del_flag"));
        else ts.setDelFlag("0");
        return ts;
    }

    /**
     * 将 Map 数据转换为 TraceStaff 对象
     */
    private TraceStaff convertToTraceStaff(Map<String, Object> data)
    {
        TraceStaff ts = new TraceStaff();
        if (data.containsKey("staff_id")) ts.setStaffId(convertToLong(data.get("staff_id")));
        if (data.containsKey("staff_position")) ts.setStaffPosition((String) data.get("staff_position"));
        if (data.containsKey("staff_name")) ts.setStaffName((String) data.get("staff_name"));
        if (data.containsKey("staff_tel")) ts.setStaffTel((String) data.get("staff_tel"));
        if (data.containsKey("staff_des")) ts.setStaffDes((String) data.get("staff_des"));
        if (data.containsKey("status")) ts.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) ts.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) ts.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) ts.setDelFlag((String) data.get("del_flag"));
        else ts.setDelFlag("0");
        return ts;
    }

    /**
     * 将 Map 数据转换为 TraceVersion 对象
     */
    private TraceVersion convertToTraceVersion(Map<String, Object> data)
    {
        TraceVersion tv = new TraceVersion();
        if (data.containsKey("version_id")) tv.setVersionId(convertToLong(data.get("version_id")));
        if (data.containsKey("sellpro_id")) tv.setSellproId(convertToLong(data.get("sellpro_id")));
        if (data.containsKey("version_code")) tv.setVersionCode((String) data.get("version_code"));
        if (data.containsKey("expire_date")) tv.setExpireDate(convertToDate(data.get("expire_date")));
        if (data.containsKey("status")) tv.setStatus((String) data.get("status"));
        if (data.containsKey("order_num")) tv.setOrderNum(convertToLong(data.get("order_num")));
        if (data.containsKey("remark")) tv.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) tv.setDelFlag((String) data.get("del_flag"));
        else tv.setDelFlag("0");
        return tv;
    }

    // ================================================================
    //  二、地块管理表 convert 方法（8 个）
    // ================================================================

    /**
     * 将 Map 数据转换为 LandAttachment 对象
     */
    private LandAttachment convertToLandAttachment(Map<String, Object> data)
    {
        LandAttachment la = new LandAttachment();
        if (data.containsKey("attachment_id")) la.setAttachmentId(convertToLong(data.get("attachment_id")));
        if (data.containsKey("land_id")) la.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("file_name")) la.setFileName((String) data.get("file_name"));
        if (data.containsKey("file_url")) la.setFileUrl((String) data.get("file_url"));
        if (data.containsKey("file_type")) la.setFileType((String) data.get("file_type"));
        if (data.containsKey("file_size")) la.setFileSize(convertToLong(data.get("file_size")));
        if (data.containsKey("upload_by")) la.setUploadBy((String) data.get("upload_by"));
        if (data.containsKey("upload_time")) la.setUploadTime(convertToDate(data.get("upload_time")));
        if (data.containsKey("remark")) la.setRemark((String) data.get("remark"));
        return la;
    }

    // ================================================================
    //  三、资产管理表 convert 方法（2 个）
    // ================================================================

    /**
     * 将 Map 数据转换为 AssetData 对象
     */
    private AssetData convertToAssetData(Map<String, Object> data)
    {
        AssetData assetData = new AssetData();
        if (data.containsKey("asset_id")) assetData.setAssetId(convertToLong(data.get("asset_id")));
        if (data.containsKey("project_id")) assetData.setProjectId(convertToLong(data.get("project_id")));
        if (data.containsKey("project_name")) assetData.setProjectName((String) data.get("project_name"));
        if (data.containsKey("item_code")) assetData.setItemCode((String) data.get("item_code"));
        if (data.containsKey("item_name")) assetData.setItemName((String) data.get("item_name"));
        if (data.containsKey("item_type")) assetData.setItemType((String) data.get("item_type"));
        if (data.containsKey("current_amount")) assetData.setCurrentAmount(convertToBigDecimal(data.get("current_amount")));
        if (data.containsKey("previous_amount")) assetData.setPreviousAmount(convertToBigDecimal(data.get("previous_amount")));
        if (data.containsKey("year_accumulated")) assetData.setYearAccumulated(convertToBigDecimal(data.get("year_accumulated")));
        if (data.containsKey("parent_id")) assetData.setParentId(convertToLong(data.get("parent_id")));
        if (data.containsKey("sort_order")) assetData.setSortOrder(convertToInteger(data.get("sort_order")));
        if (data.containsKey("report_date")) assetData.setReportDate(convertToDate(data.get("report_date")));
        if (data.containsKey("remark")) assetData.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) assetData.setDelFlag((String) data.get("del_flag"));
        else assetData.setDelFlag("0");
        return assetData;
    }

    /**
     * 将 Map 数据转换为 AssetProject 对象
     */
    private AssetProject convertToAssetProject(Map<String, Object> data)
    {
        AssetProject assetProject = new AssetProject();
        if (data.containsKey("project_id")) assetProject.setProjectId(convertToLong(data.get("project_id")));
        if (data.containsKey("project_code")) assetProject.setProjectCode((String) data.get("project_code"));
        if (data.containsKey("project_name")) assetProject.setProjectName((String) data.get("project_name"));
        if (data.containsKey("project_type")) assetProject.setProjectType((String) data.get("project_type"));
        if (data.containsKey("parent_id")) assetProject.setParentId(convertToLong(data.get("parent_id")));
        if (data.containsKey("sort_order")) assetProject.setSortOrder(convertToInteger(data.get("sort_order")));
        if (data.containsKey("status")) assetProject.setStatus((String) data.get("status"));
        if (data.containsKey("remark")) assetProject.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) assetProject.setDelFlag((String) data.get("del_flag"));
        else assetProject.setDelFlag("0");
        return assetProject;
    }

    // ================================================================
    //  四、林业模块表 convert 方法（14 个）
    // ================================================================

    private ForestLandClearing convertToForestLandClearing(Map<String, Object> data)
    {
        ForestLandClearing entity = new ForestLandClearing();
        if (data.containsKey("clearing_id")) entity.setClearingId(convertToLong(data.get("clearing_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("clearing_method")) entity.setClearingMethod((String) data.get("clearing_method"));
        if (data.containsKey("start_date")) entity.setStartDate(convertToDate(data.get("start_date")));
        if (data.containsKey("end_date")) entity.setEndDate(convertToDate(data.get("end_date")));
        if (data.containsKey("clearing_area")) entity.setClearingArea(convertToBigDecimal(data.get("clearing_area")));
        if (data.containsKey("operator_name")) entity.setOperatorName((String) data.get("operator_name"));
        if (data.containsKey("operator_phone")) entity.setOperatorPhone((String) data.get("operator_phone"));
        if (data.containsKey("supervisor_name")) entity.setSupervisorName((String) data.get("supervisor_name"));
        if (data.containsKey("clearing_images")) entity.setClearingImages((String) data.get("clearing_images"));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestSitePreparation convertToForestSitePreparation(Map<String, Object> data)
    {
        ForestSitePreparation entity = new ForestSitePreparation();
        if (data.containsKey("preparation_id")) entity.setPreparationId(convertToLong(data.get("preparation_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("hole_spec")) entity.setHoleSpec((String) data.get("hole_spec"));
        if (data.containsKey("hole_density")) entity.setHoleDensity(convertToInteger(data.get("hole_density")));
        if (data.containsKey("total_holes")) entity.setTotalHoles(convertToInteger(data.get("total_holes")));
        if (data.containsKey("start_date")) entity.setStartDate(convertToDate(data.get("start_date")));
        if (data.containsKey("end_date")) entity.setEndDate(convertToDate(data.get("end_date")));
        if (data.containsKey("base_fertilizer_type")) entity.setBaseFertilizerType((String) data.get("base_fertilizer_type"));
        if (data.containsKey("base_fertilizer_amount")) entity.setBaseFertilizerAmount(convertToBigDecimal(data.get("base_fertilizer_amount")));
        if (data.containsKey("backfill_soil")) entity.setBackfillSoil((String) data.get("backfill_soil"));
        if (data.containsKey("operator_name")) entity.setOperatorName((String) data.get("operator_name"));
        if (data.containsKey("operator_phone")) entity.setOperatorPhone((String) data.get("operator_phone"));
        if (data.containsKey("supervisor_name")) entity.setSupervisorName((String) data.get("supervisor_name"));
        if (data.containsKey("preparation_images")) entity.setPreparationImages((String) data.get("preparation_images"));
        if (data.containsKey("actual_area")) entity.setActualArea(convertToBigDecimal(data.get("actual_area")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestPlanting convertToForestPlanting(Map<String, Object> data)
    {
        ForestPlanting entity = new ForestPlanting();
        if (data.containsKey("planting_id")) entity.setPlantingId(convertToLong(data.get("planting_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("species_id")) entity.setSpeciesId(convertToLong(data.get("species_id")));
        if (data.containsKey("species_name")) entity.setSpeciesName((String) data.get("species_name"));
        if (data.containsKey("seedling_type")) entity.setSeedlingType((String) data.get("seedling_type"));
        if (data.containsKey("seedling_age")) entity.setSeedlingAge((String) data.get("seedling_age"));
        if (data.containsKey("seedling_count")) entity.setSeedlingCount(convertToInteger(data.get("seedling_count")));
        if (data.containsKey("planting_start_date")) entity.setPlantingStartDate(convertToDate(data.get("planting_start_date")));
        if (data.containsKey("planting_end_date")) entity.setPlantingEndDate(convertToDate(data.get("planting_end_date")));
        if (data.containsKey("planting_method")) entity.setPlantingMethod((String) data.get("planting_method"));
        if (data.containsKey("row_spacing")) entity.setRowSpacing(convertToBigDecimal(data.get("row_spacing")));
        if (data.containsKey("plant_spacing")) entity.setPlantSpacing(convertToBigDecimal(data.get("plant_spacing")));
        if (data.containsKey("planting_density")) entity.setPlantingDensity(convertToInteger(data.get("planting_density")));
        if (data.containsKey("operator_name")) entity.setOperatorName((String) data.get("operator_name"));
        if (data.containsKey("operator_phone")) entity.setOperatorPhone((String) data.get("operator_phone"));
        if (data.containsKey("supervisor_name")) entity.setSupervisorName((String) data.get("supervisor_name"));
        if (data.containsKey("planting_images")) entity.setPlantingImages((String) data.get("planting_images"));
        if (data.containsKey("actual_area")) entity.setActualArea(convertToBigDecimal(data.get("actual_area")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestAfforestationPlan convertToForestAfforestationPlan(Map<String, Object> data)
    {
        ForestAfforestationPlan entity = new ForestAfforestationPlan();
        if (data.containsKey("plan_id")) entity.setPlanId(convertToLong(data.get("plan_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("species_id")) entity.setSpeciesId(convertToLong(data.get("species_id")));
        if (data.containsKey("species_name")) entity.setSpeciesName((String) data.get("species_name"));
        if (data.containsKey("afforestation_mode")) entity.setAfforestationMode((String) data.get("afforestation_mode"));
        if (data.containsKey("mixed_species")) entity.setMixedSpecies((String) data.get("mixed_species"));
        if (data.containsKey("mixed_ratio")) entity.setMixedRatio((String) data.get("mixed_ratio"));
        if (data.containsKey("planting_density")) entity.setPlantingDensity(convertToInteger(data.get("planting_density")));
        if (data.containsKey("row_spacing")) entity.setRowSpacing(convertToBigDecimal(data.get("row_spacing")));
        if (data.containsKey("plant_spacing")) entity.setPlantSpacing(convertToBigDecimal(data.get("plant_spacing")));
        if (data.containsKey("plan_year")) entity.setPlanYear(convertToInteger(data.get("plan_year")));
        if (data.containsKey("plan_season")) entity.setPlanSeason((String) data.get("plan_season"));
        if (data.containsKey("plan_images")) entity.setPlanImages((String) data.get("plan_images"));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestTendingFertilization convertToForestTendingFertilization(Map<String, Object> data)
    {
        ForestTendingFertilization entity = new ForestTendingFertilization();
        if (data.containsKey("tending_id")) entity.setTendingId(convertToLong(data.get("tending_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("tending_type")) entity.setTendingType((String) data.get("tending_type"));
        if (data.containsKey("tending_method")) entity.setTendingMethod((String) data.get("tending_method"));
        if (data.containsKey("operation_date_start")) entity.setOperationDateStart(convertToDate(data.get("operation_date_start")));
        if (data.containsKey("operation_date_end")) entity.setOperationDateEnd(convertToDate(data.get("operation_date_end")));
        if (data.containsKey("fertilizer_type")) entity.setFertilizerType((String) data.get("fertilizer_type"));
        if (data.containsKey("fertilizer_amount")) entity.setFertilizerAmount(convertToBigDecimal(data.get("fertilizer_amount")));
        if (data.containsKey("fertilization_method")) entity.setFertilizationMethod((String) data.get("fertilization_method"));
        if (data.containsKey("irrigation_amount")) entity.setIrrigationAmount(convertToBigDecimal(data.get("irrigation_amount")));
        if (data.containsKey("operator_name")) entity.setOperatorName((String) data.get("operator_name"));
        if (data.containsKey("operator_phone")) entity.setOperatorPhone((String) data.get("operator_phone"));
        if (data.containsKey("supervisor_name")) entity.setSupervisorName((String) data.get("supervisor_name"));
        if (data.containsKey("tending_images")) entity.setTendingImages((String) data.get("tending_images"));
        if (data.containsKey("actual_area")) entity.setActualArea(convertToBigDecimal(data.get("actual_area")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestWeedingBrush convertToForestWeedingBrush(Map<String, Object> data)
    {
        ForestWeedingBrush entity = new ForestWeedingBrush();
        if (data.containsKey("weeding_id")) entity.setWeedingId(convertToLong(data.get("weeding_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("weeding_type")) entity.setWeedingType((String) data.get("weeding_type"));
        if (data.containsKey("weeding_method")) entity.setWeedingMethod((String) data.get("weeding_method"));
        if (data.containsKey("start_date")) entity.setStartDate(convertToDate(data.get("start_date")));
        if (data.containsKey("end_date")) entity.setEndDate(convertToDate(data.get("end_date")));
        if (data.containsKey("material_id")) entity.setMaterialId(convertToLong(data.get("material_id")));
        if (data.containsKey("herbicide_name")) entity.setHerbicideName((String) data.get("herbicide_name"));
        if (data.containsKey("herbicide_amount")) entity.setHerbicideAmount(convertToBigDecimal(data.get("herbicide_amount")));
        if (data.containsKey("is_dilution")) entity.setIsDilution((String) data.get("is_dilution"));
        if (data.containsKey("spray_tool")) entity.setSprayTool((String) data.get("spray_tool"));
        if (data.containsKey("water_amount")) entity.setWaterAmount(convertToBigDecimal(data.get("water_amount")));
        if (data.containsKey("operator_name")) entity.setOperatorName((String) data.get("operator_name"));
        if (data.containsKey("operator_phone")) entity.setOperatorPhone((String) data.get("operator_phone"));
        if (data.containsKey("supervisor_name")) entity.setSupervisorName((String) data.get("supervisor_name"));
        if (data.containsKey("weeding_images")) entity.setWeedingImages((String) data.get("weeding_images"));
        if (data.containsKey("actual_area")) entity.setActualArea(convertToBigDecimal(data.get("actual_area")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestPestControl convertToForestPestControl(Map<String, Object> data)
    {
        ForestPestControl entity = new ForestPestControl();
        if (data.containsKey("control_id")) entity.setControlId(convertToLong(data.get("control_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("pest_type")) entity.setPestType((String) data.get("pest_type"));
        if (data.containsKey("pest_name")) entity.setPestName((String) data.get("pest_name"));
        if (data.containsKey("damage_level")) entity.setDamageLevel((String) data.get("damage_level"));
        if (data.containsKey("damage_area")) entity.setDamageArea(convertToBigDecimal(data.get("damage_area")));
        if (data.containsKey("control_method")) entity.setControlMethod((String) data.get("control_method"));
        if (data.containsKey("control_times")) entity.setControlTimes(convertToInteger(data.get("control_times")));
        if (data.containsKey("operation_date_start")) entity.setOperationDateStart(convertToDate(data.get("operation_date_start")));
        if (data.containsKey("operation_date_end")) entity.setOperationDateEnd(convertToDate(data.get("operation_date_end")));
        if (data.containsKey("material_id")) entity.setMaterialId(convertToLong(data.get("material_id")));
        if (data.containsKey("pesticide_name")) entity.setPesticideName((String) data.get("pesticide_name"));
        if (data.containsKey("pesticide_amount")) entity.setPesticideAmount(convertToBigDecimal(data.get("pesticide_amount")));
        if (data.containsKey("is_dilution")) entity.setIsDilution((String) data.get("is_dilution"));
        if (data.containsKey("dilution_images")) entity.setDilutionImages((String) data.get("dilution_images"));
        if (data.containsKey("spray_tool")) entity.setSprayTool((String) data.get("spray_tool"));
        if (data.containsKey("water_amount")) entity.setWaterAmount(convertToBigDecimal(data.get("water_amount")));
        if (data.containsKey("operator_name")) entity.setOperatorName((String) data.get("operator_name"));
        if (data.containsKey("operator_phone")) entity.setOperatorPhone((String) data.get("operator_phone"));
        if (data.containsKey("supervisor_name")) entity.setSupervisorName((String) data.get("supervisor_name"));
        if (data.containsKey("control_images")) entity.setControlImages((String) data.get("control_images"));
        if (data.containsKey("actual_area")) entity.setActualArea(convertToBigDecimal(data.get("actual_area")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestPruning convertToForestPruning(Map<String, Object> data)
    {
        ForestPruning entity = new ForestPruning();
        if (data.containsKey("pruning_id")) entity.setPruningId(convertToLong(data.get("pruning_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("pruning_type")) entity.setPruningType((String) data.get("pruning_type"));
        if (data.containsKey("pruning_height")) entity.setPruningHeight(convertToBigDecimal(data.get("pruning_height")));
        if (data.containsKey("start_date")) entity.setStartDate(convertToDate(data.get("start_date")));
        if (data.containsKey("end_date")) entity.setEndDate(convertToDate(data.get("end_date")));
        if (data.containsKey("tool_type")) entity.setToolType((String) data.get("tool_type"));
        if (data.containsKey("operator_name")) entity.setOperatorName((String) data.get("operator_name"));
        if (data.containsKey("operator_phone")) entity.setOperatorPhone((String) data.get("operator_phone"));
        if (data.containsKey("supervisor_name")) entity.setSupervisorName((String) data.get("supervisor_name"));
        if (data.containsKey("pruning_images")) entity.setPruningImages((String) data.get("pruning_images"));
        if (data.containsKey("actual_area")) entity.setActualArea(convertToBigDecimal(data.get("actual_area")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestSurvivalCheck convertToForestSurvivalCheck(Map<String, Object> data)
    {
        ForestSurvivalCheck entity = new ForestSurvivalCheck();
        if (data.containsKey("check_id")) entity.setCheckId(convertToLong(data.get("check_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("sample_count")) entity.setSampleCount(convertToInteger(data.get("sample_count")));
        if (data.containsKey("sample_area")) entity.setSampleArea(convertToBigDecimal(data.get("sample_area")));
        if (data.containsKey("total_planted")) entity.setTotalPlanted(convertToInteger(data.get("total_planted")));
        if (data.containsKey("survived_count")) entity.setSurvivedCount(convertToInteger(data.get("survived_count")));
        if (data.containsKey("survival_rate")) entity.setSurvivalRate(convertToBigDecimal(data.get("survival_rate")));
        if (data.containsKey("death_cause")) entity.setDeathCause((String) data.get("death_cause"));
        if (data.containsKey("replant_needed")) entity.setReplantNeeded((String) data.get("replant_needed"));
        if (data.containsKey("replant_count")) entity.setReplantCount(convertToInteger(data.get("replant_count")));
        if (data.containsKey("surveyor")) entity.setSurveyor((String) data.get("surveyor"));
        if (data.containsKey("survey_date")) entity.setSurveyDate(convertToDate(data.get("survey_date")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("images")) entity.setImages((String) data.get("images"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestGrowthMeasurement convertToForestGrowthMeasurement(Map<String, Object> data)
    {
        ForestGrowthMeasurement entity = new ForestGrowthMeasurement();
        if (data.containsKey("measurement_id")) entity.setMeasurementId(convertToLong(data.get("measurement_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("sample_count")) entity.setSampleCount(convertToInteger(data.get("sample_count")));
        if (data.containsKey("avg_height")) entity.setAvgHeight(convertToBigDecimal(data.get("avg_height")));
        if (data.containsKey("avg_dbh")) entity.setAvgDbh(convertToBigDecimal(data.get("avg_dbh")));
        if (data.containsKey("avg_crown_width")) entity.setAvgCrownWidth(convertToBigDecimal(data.get("avg_crown_width")));
        if (data.containsKey("height_growth")) entity.setHeightGrowth(convertToBigDecimal(data.get("height_growth")));
        if (data.containsKey("dbh_growth")) entity.setDbhGrowth(convertToBigDecimal(data.get("dbh_growth")));
        if (data.containsKey("pest_disease_status")) entity.setPestDiseaseStatus((String) data.get("pest_disease_status"));
        if (data.containsKey("pest_disease_images")) entity.setPestDiseaseImages((String) data.get("pest_disease_images"));
        if (data.containsKey("weed_status")) entity.setWeedStatus((String) data.get("weed_status"));
        if (data.containsKey("weed_images")) entity.setWeedImages((String) data.get("weed_images"));
        if (data.containsKey("natural_disaster")) entity.setNaturalDisaster((String) data.get("natural_disaster"));
        if (data.containsKey("surveyor")) entity.setSurveyor((String) data.get("surveyor"));
        if (data.containsKey("survey_date")) entity.setSurveyDate(convertToDate(data.get("survey_date")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestCanopySurvey convertToForestCanopySurvey(Map<String, Object> data)
    {
        ForestCanopySurvey entity = new ForestCanopySurvey();
        if (data.containsKey("survey_id")) entity.setSurveyId(convertToLong(data.get("survey_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("sample_count")) entity.setSampleCount(convertToInteger(data.get("sample_count")));
        if (data.containsKey("canopy_density")) entity.setCanopyDensity(convertToBigDecimal(data.get("canopy_density")));
        if (data.containsKey("canopy_density_level")) entity.setCanopyDensityLevel((String) data.get("canopy_density_level"));
        if (data.containsKey("understory_vegetation")) entity.setUnderstoryVegetation((String) data.get("understory_vegetation"));
        if (data.containsKey("natural_regeneration")) entity.setNaturalRegeneration((String) data.get("natural_regeneration"));
        if (data.containsKey("stand_structure")) entity.setStandStructure((String) data.get("stand_structure"));
        if (data.containsKey("surveyor")) entity.setSurveyor((String) data.get("surveyor"));
        if (data.containsKey("survey_date")) entity.setSurveyDate(convertToDate(data.get("survey_date")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestVolumeEstimation convertToForestVolumeEstimation(Map<String, Object> data)
    {
        ForestVolumeEstimation entity = new ForestVolumeEstimation();
        if (data.containsKey("estimation_id")) entity.setEstimationId(convertToLong(data.get("estimation_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("sample_count")) entity.setSampleCount(convertToInteger(data.get("sample_count")));
        if (data.containsKey("avg_height")) entity.setAvgHeight(convertToBigDecimal(data.get("avg_height")));
        if (data.containsKey("avg_dbh")) entity.setAvgDbh(convertToBigDecimal(data.get("avg_dbh")));
        if (data.containsKey("stand_density")) entity.setStandDensity(convertToInteger(data.get("stand_density")));
        if (data.containsKey("volume_per_mu")) entity.setVolumePerMu(convertToBigDecimal(data.get("volume_per_mu")));
        if (data.containsKey("volume_per_hectare")) entity.setVolumePerHectare(convertToBigDecimal(data.get("volume_per_hectare")));
        if (data.containsKey("total_volume")) entity.setTotalVolume(convertToBigDecimal(data.get("total_volume")));
        if (data.containsKey("annual_growth")) entity.setAnnualGrowth(convertToBigDecimal(data.get("annual_growth")));
        if (data.containsKey("growth_rate")) entity.setGrowthRate(convertToBigDecimal(data.get("growth_rate")));
        if (data.containsKey("natural_disaster_name")) entity.setNaturalDisasterName((String) data.get("natural_disaster_name"));
        if (data.containsKey("natural_disaster_area")) entity.setNaturalDisasterArea(convertToBigDecimal(data.get("natural_disaster_area")));
        if (data.containsKey("disease_name")) entity.setDiseaseName((String) data.get("disease_name"));
        if (data.containsKey("disease_area")) entity.setDiseaseArea(convertToBigDecimal(data.get("disease_area")));
        if (data.containsKey("pest_name")) entity.setPestName((String) data.get("pest_name"));
        if (data.containsKey("pest_area")) entity.setPestArea(convertToBigDecimal(data.get("pest_area")));
        if (data.containsKey("surveyor")) entity.setSurveyor((String) data.get("surveyor"));
        if (data.containsKey("survey_date")) entity.setSurveyDate(convertToDate(data.get("survey_date")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("images")) entity.setImages((String) data.get("images"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestHarvestRecord convertToForestHarvestRecord(Map<String, Object> data)
    {
        ForestHarvestRecord entity = new ForestHarvestRecord();
        if (data.containsKey("harvest_id")) entity.setHarvestId(convertToLong(data.get("harvest_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("harvest_type")) entity.setHarvestType((String) data.get("harvest_type"));
        if (data.containsKey("harvest_method")) entity.setHarvestMethod((String) data.get("harvest_method"));
        if (data.containsKey("harvest_area")) entity.setHarvestArea(convertToBigDecimal(data.get("harvest_area")));
        if (data.containsKey("harvest_start_date")) entity.setHarvestStartDate(convertToDate(data.get("harvest_start_date")));
        if (data.containsKey("harvest_end_date")) entity.setHarvestEndDate(convertToDate(data.get("harvest_end_date")));
        if (data.containsKey("harvested_trees")) entity.setHarvestedTrees(convertToInteger(data.get("harvested_trees")));
        if (data.containsKey("total_volume")) entity.setTotalVolume(convertToBigDecimal(data.get("total_volume")));
        if (data.containsKey("timber_output")) entity.setTimberOutput(convertToBigDecimal(data.get("timber_output")));
        if (data.containsKey("output_rate")) entity.setOutputRate(convertToBigDecimal(data.get("output_rate")));
        if (data.containsKey("residue_treatment")) entity.setResidueTreatment((String) data.get("residue_treatment"));
        if (data.containsKey("operator_name")) entity.setOperatorName((String) data.get("operator_name"));
        if (data.containsKey("operator_phone")) entity.setOperatorPhone((String) data.get("operator_phone"));
        if (data.containsKey("supervisor_name")) entity.setSupervisorName((String) data.get("supervisor_name"));
        if (data.containsKey("harvest_images")) entity.setHarvestImages((String) data.get("harvest_images"));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    private ForestTimberScaling convertToForestTimberScaling(Map<String, Object> data)
    {
        ForestTimberScaling entity = new ForestTimberScaling();
        if (data.containsKey("scaling_id")) entity.setScalingId(convertToLong(data.get("scaling_id")));
        if (data.containsKey("harvest_id")) entity.setHarvestId(convertToLong(data.get("harvest_id")));
        if (data.containsKey("land_id")) entity.setLandId(convertToLong(data.get("land_id")));
        if (data.containsKey("land_name")) entity.setLandName((String) data.get("land_name"));
        if (data.containsKey("species_name")) entity.setSpeciesName((String) data.get("species_name"));
        if (data.containsKey("log_grade")) entity.setLogGrade((String) data.get("log_grade"));
        if (data.containsKey("log_length")) entity.setLogLength(convertToBigDecimal(data.get("log_length")));
        if (data.containsKey("log_diameter")) entity.setLogDiameter(convertToBigDecimal(data.get("log_diameter")));
        if (data.containsKey("log_count")) entity.setLogCount(convertToInteger(data.get("log_count")));
        if (data.containsKey("log_volume")) entity.setLogVolume(convertToBigDecimal(data.get("log_volume")));
        if (data.containsKey("total_volume")) entity.setTotalVolume(convertToBigDecimal(data.get("total_volume")));
        if (data.containsKey("usage")) entity.setUsage((String) data.get("usage"));
        if (data.containsKey("surveyor")) entity.setSurveyor((String) data.get("surveyor"));
        if (data.containsKey("survey_date")) entity.setSurveyDate(convertToDate(data.get("survey_date")));
        if (data.containsKey("remark")) entity.setRemark((String) data.get("remark"));
        if (data.containsKey("del_flag")) entity.setDelFlag((String) data.get("del_flag"));
        else entity.setDelFlag("0");
        return entity;
    }

    // ================================================================
    //  辅助类型转换方法
    // ================================================================

    private Long convertToLong(Object value)
    {
        if (value == null) return null;
        if (value instanceof Long) return (Long) value;
        if (value instanceof Number) return ((Number) value).longValue();
        try { return Long.parseLong(value.toString().trim()); }
        catch (NumberFormatException e) { return null; }
    }

    private Integer convertToInteger(Object value)
    {
        if (value == null) return null;
        if (value instanceof Integer) return (Integer) value;
        if (value instanceof Number) return ((Number) value).intValue();
        try { return Integer.parseInt(value.toString().trim()); }
        catch (NumberFormatException e) { return null; }
    }

    private BigDecimal convertToBigDecimal(Object value)
    {
        if (value == null) return null;
        if (value instanceof BigDecimal) return (BigDecimal) value;
        try { return new BigDecimal(value.toString().trim()); }
        catch (NumberFormatException e) { return null; }
    }

    private Date convertToDate(Object value)
    {
        if (value == null) return null;
        if (value instanceof Date) return (Date) value;
        try
        {
            String str = value.toString().trim();
            if (str.contains("-"))
            {
                if (str.length() <= 10) return new java.text.SimpleDateFormat("yyyy-MM-dd").parse(str);
                else return new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss").parse(str);
            }
            if (str.contains("/"))
            {
                if (str.length() <= 10) return new java.text.SimpleDateFormat("yyyy/MM/dd").parse(str);
                else return new java.text.SimpleDateFormat("yyyy/MM/dd HH:mm:ss").parse(str);
            }
            return new java.text.SimpleDateFormat("yyyy-MM-dd").parse(str);
        }
        catch (Exception e) { return null; }
    }
}