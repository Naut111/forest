package com.frog.ai.tools;

import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.JSONArray;
import com.alibaba.fastjson.JSONObject;
import com.frog.agriculture.domain.Baseinfo;
import com.frog.agriculture.domain.CropBatch;
import com.frog.agriculture.domain.Land;
import com.frog.agriculture.service.IBaseinfoService;
import com.frog.agriculture.service.ICropBatchService;
import com.frog.agriculture.service.ILandService;
import com.frog.iot.domain.AlertLog;
import com.frog.iot.domain.Device;
import com.frog.iot.domain.DeviceLog;
import com.frog.iot.service.IAlertLogService;
import com.frog.iot.service.IDeviceLogService;
import com.frog.iot.service.IDeviceService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import javax.annotation.PostConstruct;
import java.util.*;
import java.util.function.Function;

/**
 * AI工具执行器 - 注册并执行所有可供AI调用的工具函数
 */
@Component
public class AiToolExecutor {

    private static final Logger log = LoggerFactory.getLogger(AiToolExecutor.class);

    @Autowired
    private IDeviceService deviceService;

    @Autowired
    private IDeviceLogService deviceLogService;

    @Autowired
    private IAlertLogService alertLogService;

    @Autowired
    private ILandService landService;

    @Autowired
    private ICropBatchService cropBatchService;

    @Autowired
    private IBaseinfoService baseinfoService;

    /** 工具名称 -> 执行函数 */
    private final Map<String, Function<JSONObject, String>> toolFunctions = new LinkedHashMap<>();

    /** 工具定义列表 */
    private final List<AiToolDefinition> toolDefinitions = new ArrayList<>();

    @PostConstruct
    public void init() {
        registerTool(
                "queryDeviceStatus",
                "查询所有设备的状态汇总，返回各状态（在线/离线/未激活/禁用）的设备数量",
                "{\"type\":\"object\",\"properties\":{},\"required\":[]}",
                this::queryDeviceStatus
        );

        registerTool(
                "queryDeviceLogs",
                "查询设备日志记录，可按设备编号过滤，返回最近的日志列表",
                "{\"type\":\"object\",\"properties\":{\"serialNumber\":{\"type\":\"string\",\"description\":\"设备编号，可选，为空则查全部\"},\"limit\":{\"type\":\"integer\",\"description\":\"返回数量，默认10\"}},\"required\":[]}",
                this::queryDeviceLogs
        );

        registerTool(
                "queryLandInfo",
                "查询所有地块信息，返回地块名称、面积、当前种植批次等",
                "{\"type\":\"object\",\"properties\":{},\"required\":[]}",
                this::queryLandInfo
        );

        registerTool(
                "queryCropBatch",
                "查询种植批次列表，返回当前活跃的种植批次信息",
                "{\"type\":\"object\",\"properties\":{},\"required\":[]}",
                this::queryCropBatch
        );

        registerTool(
                "queryAlertLogs",
                "查询告警日志，可按告警级别过滤，返回最近的告警记录",
                "{\"type\":\"object\",\"properties\":{\"level\":{\"type\":\"integer\",\"description\":\"告警级别，可选，为空则查全部\"},\"limit\":{\"type\":\"integer\",\"description\":\"返回数量，默认10\"}},\"required\":[]}",
                this::queryAlertLogs
        );

        registerTool(
                "queryBaseInfo",
                "查询基地基本信息，返回农场名称、地址、面积等概要信息",
                "{\"type\":\"object\",\"properties\":{},\"required\":[]}",
                this::queryBaseInfo
        );
    }

    private void registerTool(String name, String description, String parametersSchema,
                              Function<JSONObject, String> executor) {
        toolDefinitions.add(new AiToolDefinition(name, description, parametersSchema));
        toolFunctions.put(name, executor);
    }

    /**
     * 获取所有工具定义
     */
    public List<AiToolDefinition> getToolDefinitions() {
        return Collections.unmodifiableList(toolDefinitions);
    }

    /**
     * 执行指定工具
     */
    public String executeTool(String name, JSONObject arguments) {
        Function<JSONObject, String> func = toolFunctions.get(name);
        if (func == null) {
            return "{\"error\":\"未知工具: " + name + "\"}";
        }
        try {
            return func.apply(arguments != null ? arguments : new JSONObject());
        } catch (Exception e) {
            log.error("执行工具 {} 失败", name, e);
            return "{\"error\":\"工具执行失败: " + e.getMessage() + "\"}";
        }
    }

    // ==================== 工具实现 ====================

    private String queryDeviceStatus(JSONObject args) {
        List<Device> devices = deviceService.selectDeviceList(new Device());
        Map<String, Integer> statusCount = new LinkedHashMap<>();
        statusCount.put("在线", 0);
        statusCount.put("离线", 0);
        statusCount.put("未激活", 0);
        statusCount.put("禁用", 0);

        for (Device d : devices) {
            Integer status = d.getStatus();
            if (status == null) continue;
            switch (status) {
                case 1: statusCount.merge("在线", 1, Integer::sum); break;
                case 2: statusCount.merge("离线", 1, Integer::sum); break;
                case 3: statusCount.merge("未激活", 1, Integer::sum); break;
                case 4: statusCount.merge("禁用", 1, Integer::sum); break;
                default: break;
            }
        }

        JSONObject result = new JSONObject();
        result.put("总设备数", devices.size());
        result.put("状态统计", statusCount);
        return result.toJSONString();
    }

    private String queryDeviceLogs(JSONObject args) {
        DeviceLog query = new DeviceLog();
        String serialNumber = args.getString("serialNumber");
        if (serialNumber != null && !serialNumber.isEmpty()) {
            query.setSerialNumber(serialNumber);
        }
        int limit = args.getIntValue("limit");
        if (limit <= 0) limit = 10;

        List<DeviceLog> logs = deviceLogService.selectDeviceLogList(query);
        List<DeviceLog> result = logs.size() > limit ? logs.subList(0, limit) : logs;

        return JSON.toJSONString(result);
    }

    private String queryLandInfo(JSONObject args) {
        List<Land> lands = landService.selectLandList(new Land());
        JSONArray arr = new JSONArray();
        for (Land land : lands) {
            JSONObject obj = new JSONObject();
            obj.put("landName", land.getLandName());
            obj.put("landArea", land.getLandArea());
            obj.put("status", land.getStatus());
            obj.put("currentBatch", land.getCurrentBatch());
            arr.add(obj);
        }
        JSONObject result = new JSONObject();
        result.put("总地块数", lands.size());
        result.put("地块列表", arr);
        return result.toJSONString();
    }

    private String queryCropBatch(JSONObject args) {
        List<CropBatch> batches = cropBatchService.selectCropBatchList(new CropBatch());
        JSONArray arr = new JSONArray();
        for (CropBatch batch : batches) {
            JSONObject obj = new JSONObject();
            obj.put("batchName", batch.getBatchName());
            obj.put("batchId", batch.getBatchId());
            obj.put("cropArea", batch.getCropArea());
            obj.put("status", batch.getStatus());
            arr.add(obj);
        }
        JSONObject result = new JSONObject();
        result.put("总批次数", batches.size());
        result.put("批次列表", arr);
        return result.toJSONString();
    }

    private String queryAlertLogs(JSONObject args) {
        try {
            AlertLog query = new AlertLog();
            Long level = args.getLong("level");
            if (level != null) {
                query.setAlertLevel(level);
            }
            int limit = args.getIntValue("limit");
            if (limit <= 0) limit = 10;

            List<AlertLog> logs = alertLogService.selectAlertLogList(query);
            List<AlertLog> result = logs.size() > limit ? logs.subList(0, limit) : logs;

            JSONObject json = new JSONObject();
            json.put("总告警数", result.size());
            JSONArray arr = new JSONArray();
            for (AlertLog log : result) {
                JSONObject item = new JSONObject();
                item.put("alertName", log.getAlertName());
                item.put("alertLevel", log.getAlertLevel());
                item.put("status", log.getStatus());
                item.put("createTime", log.getCreateTime());
                arr.add(item);
            }
            json.put("告警列表", arr);
            return json.toJSONString();
        } catch (Exception e) {
            return "{\"error\":\"告警查询失败: " + e.getMessage() + "\",\"告警列表\":[]}";
        }
    }

    private String queryBaseInfo(JSONObject args) {
        try {
            Baseinfo info = baseinfoService.selectBaseinfoLimitOne();
            if (info == null) {
                return "{\"message\":\"暂无基地信息\"}";
            }
            JSONObject result = new JSONObject();
            result.put("baseName", info.getBaseName());
            result.put("baseAddress", info.getBaseAddress());
            result.put("baseArea", info.getBaseArea());
            result.put("baseLeader", info.getBaseLeader());
            result.put("leaderTel", info.getLeaderTel());
            return result.toJSONString();
        } catch (Exception e) {
            return "{\"error\":\"基地查询失败: " + e.getMessage() + "\"}";
        }
    }
}
