package com.frog.ai.controller;

import com.alibaba.fastjson.JSONObject;
import com.frog.ai.domain.AiChatMessage;
import com.frog.ai.service.IAiModelService;
import com.frog.ai.tools.AiToolExecutor;
import com.frog.common.core.controller.BaseController;
import com.frog.common.core.domain.AjaxResult;
import io.swagger.annotations.Api;
import io.swagger.annotations.ApiOperation;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.ArrayList;
import java.util.List;

/**
 * AI数据分析控制器
 */
@Api(tags = "AI数据分析")
@RestController
@RequestMapping("/ai/analysis")
public class AiAnalysisController extends BaseController {

    @Autowired
    private IAiModelService aiModelService;

    @Autowired
    private AiToolExecutor toolExecutor;

    @ApiOperation("生成农场状态摘要")
    @PostMapping("/summary")
    public AjaxResult generateSummary() {
        // 自动采集所有数据
        String deviceStatus = toolExecutor.executeTool("queryDeviceStatus", new JSONObject());
        String landInfo = toolExecutor.executeTool("queryLandInfo", new JSONObject());
        String cropBatch = toolExecutor.executeTool("queryCropBatch", new JSONObject());
        String alertLogs = toolExecutor.executeTool("queryAlertLogs", new JSONObject());
        String baseInfo = toolExecutor.executeTool("queryBaseInfo", new JSONObject());

        // 构造分析请求
        String prompt = "请根据以下数据，生成一份简洁的农场状态摘要报告（200字以内），包括：设备运行情况、种植状况、告警概况、建议。\n\n" +
                "【设备状态】\n" + deviceStatus + "\n\n" +
                "【地块信息】\n" + landInfo + "\n\n" +
                "【种植批次】\n" + cropBatch + "\n\n" +
                "【近期告警】\n" + alertLogs + "\n\n" +
                "【基地信息】\n" + baseInfo;

        List<AiChatMessage> messages = new ArrayList<>();
        AiChatMessage userMsg = new AiChatMessage();
        userMsg.setRole("user");
        userMsg.setContent(prompt);
        messages.add(userMsg);

        String analysis = aiModelService.chat("你是一个专业的农业数据分析师。请用中文输出简洁专业的分析报告。", messages);
        return AjaxResult.success("analysis", analysis);
    }

    @ApiOperation("异常检测分析")
    @PostMapping("/anomaly")
    public AjaxResult anomalyDetection() {
        // 获取设备日志和告警数据
        JSONObject params = new JSONObject();
        params.put("limit", 50);
        String deviceLogs = toolExecutor.executeTool("queryDeviceLogs", params);
        String alertLogs = toolExecutor.executeTool("queryAlertLogs", params);

        String prompt = "请分析以下IoT设备数据和告警记录，识别任何异常模式：\n" +
                "1. 是否有传感器数据异常（超出正常范围、突变、持续偏移等）\n" +
                "2. 是否有设备频繁离线或状态异常\n" +
                "3. 告警是否有集中爆发的趋势\n" +
                "4. 给出具体的建议和需要关注的设备\n\n" +
                "【设备日志】\n" + deviceLogs + "\n\n" +
                "【告警记录】\n" + alertLogs;

        List<AiChatMessage> messages = new ArrayList<>();
        AiChatMessage userMsg = new AiChatMessage();
        userMsg.setRole("user");
        userMsg.setContent(prompt);
        messages.add(userMsg);

        String analysis = aiModelService.chat("你是一个IoT设备异常检测专家。分析数据后给出结构化的异常报告，包括风险等级、异常描述和建议。", messages);
        return AjaxResult.success("analysis", analysis);
    }

    @ApiOperation("生成种植分析报告")
    @PostMapping("/report")
    public AjaxResult generateReport() {
        String landInfo = toolExecutor.executeTool("queryLandInfo", new JSONObject());
        String cropBatch = toolExecutor.executeTool("queryCropBatch", new JSONObject());
        String baseInfo = toolExecutor.executeTool("queryBaseInfo", new JSONObject());

        JSONObject logParams = new JSONObject();
        logParams.put("limit", 30);
        String deviceLogs = toolExecutor.executeTool("queryDeviceLogs", logParams);

        String prompt = "请根据以下数据生成一份种植分析报告，包括：\n" +
                "1. 当前种植概况（面积、品种、批次状态）\n" +
                "2. 环境监测数据分析（温度、湿度等趋势）\n" +
                "3. 生长阶段评估和建议\n" +
                "4. 风险预警\n" +
                "5. 下一步操作建议\n\n" +
                "【基地信息】\n" + baseInfo + "\n\n" +
                "【地块信息】\n" + landInfo + "\n\n" +
                "【种植批次】\n" + cropBatch + "\n\n" +
                "【环境数据】\n" + deviceLogs;

        List<AiChatMessage> messages = new ArrayList<>();
        AiChatMessage userMsg = new AiChatMessage();
        userMsg.setRole("user");
        userMsg.setContent(prompt);
        messages.add(userMsg);

        String analysis = aiModelService.chat("你是一个资深农业顾问。请生成专业的种植分析报告，格式清晰，数据支撑。", messages);
        return AjaxResult.success("analysis", analysis);
    }
}
