package com.frog.agriculture.controller;

import java.io.IOException;
import java.util.Date;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;
import com.frog.common.annotation.Log;
import com.frog.common.core.controller.BaseController;
import com.frog.common.core.domain.AjaxResult;
import com.frog.common.core.page.TableDataInfo;
import com.frog.common.enums.BusinessType;
import com.frog.agriculture.domain.ImportRecord;
import com.frog.agriculture.service.IImportRecordService;
import com.frog.agriculture.service.AgricultureDataImportService;

/**
 * 农业数据导入Controller
 * 
 * @author frog
 */
@RestController
@RequestMapping("/agriculture/import")
public class AgricultureImportController extends BaseController
{
    private static final Logger log = LoggerFactory.getLogger(AgricultureImportController.class);

    @Autowired
    private IImportRecordService importRecordService;

    @Autowired
    private AgricultureDataImportService dataImportService;

    @Autowired
    private RestTemplate restTemplate;

    @Value("${agriculture.kb-platform.url:http://localhost:18080}")
    private String kbPlatformUrl;

    /**
     * 上传文件并解析导入
     */
    @Log(title = "农业数据导入", businessType = BusinessType.IMPORT)
    @PostMapping("/upload")
    public AjaxResult uploadFile(@RequestParam("file") MultipartFile file)
    {
        if (file.isEmpty())
        {
            return AjaxResult.error("上传文件不能为空");
        }

        String originalFilename = file.getOriginalFilename();
        String fileExt = "";
        if (originalFilename != null && originalFilename.contains("."))
        {
            fileExt = originalFilename.substring(originalFilename.lastIndexOf(".")).toLowerCase();
        }

        // 验证文件格式
        if (!isValidFileType(fileExt))
        {
            return AjaxResult.error("不支持的文件格式，仅支持 Excel/PDF/DOCX/图片 文件");
        }

        // 验证文件大小（100MB）
        if (file.getSize() > 100 * 1024 * 1024)
        {
            return AjaxResult.error("文件大小不能超过 100MB");
        }

        try
        {
            // 直接使用内存流调用 KB 平台解析接口（不需要临时文件）
            Map<String, Object> parseResult = callKbPlatformParse(file, originalFilename);

            // 处理解析结果并写入数据库
            Map<String, Object> importResult = processParseResult(parseResult, originalFilename, file.getSize(), fileExt);

            if ((Boolean) importResult.get("success"))
            {
                return AjaxResult.success("导入成功", importResult);
            }
            else
            {
                return AjaxResult.error("导入失败: " + importResult.get("message"));
            }
        }
        catch (Exception e)
        {
            log.error("文件导入失败", e);
            return AjaxResult.error("文件导入失败: " + e.getMessage());
        }
    }

    /**
     * 调用 KB 平台解析接口（使用内存流，不需要临时文件）
     */
    @SuppressWarnings("unchecked")
    private Map<String, Object> callKbPlatformParse(MultipartFile file, String originalFilename) throws IOException
    {
        String url = kbPlatformUrl + "/api/kb/agriculture:parse";

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        // 直接使用 ByteArrayResource，不需要保存到临时文件
        body.add("file", new ByteArrayResource(file.getBytes()) {
            @Override
            public String getFilename() {
                return originalFilename;
            }
        });
        body.add("dry_run", "false");

        HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

        log.info("调用 KB 平台解析接口: {}", url);

        ResponseEntity<Map> response = restTemplate.postForEntity(url, requestEntity, Map.class);

        if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null)
        {
            Map<String, Object> result = response.getBody();
            log.info("KB 平台解析结果: {}", result);
            return result;
        }
        else
        {
            throw new RuntimeException("KB 平台解析失败");
        }
    }

    /**
     * 处理解析结果并写入数据库
     */
    @SuppressWarnings("unchecked")
    private Map<String, Object> processParseResult(Map<String, Object> parseResult, String fileName, Long fileSize, String fileType)
    {
        Map<String, Object> result = new HashMap<>();
        result.put("success", false);

        try
        {
            String tableName = (String) parseResult.get("table_name");
            List<Map<String, Object>> dataList = (List<Map<String, Object>>) parseResult.get("data");
            Map<String, Object> parseReport = (Map<String, Object>) parseResult.get("parse_report");

            if (dataList == null || dataList.isEmpty())
            {
                result.put("message", "未解析到数据");
                return result;
            }

            int totalRows = dataList.size();
            
            log.info("开始写入数据库，表名: {}, 数据量: {}", tableName, totalRows);

            // 调用数据导入服务，根据表名动态写入
            int[] importCounts = dataImportService.importDataByTableName(tableName, dataList);
            int successRows = importCounts[0];
            int failedRows = importCounts[1];

            // 保存导入记录
            ImportRecord importRecord = new ImportRecord();
            importRecord.setFileName(fileName);
            importRecord.setFileType(fileType);
            importRecord.setFileSize(fileSize);
            importRecord.setTargetTable(tableName);
            importRecord.setTotalRows(totalRows);
            importRecord.setSuccessRows(successRows);
            importRecord.setFailedRows(failedRows);
            importRecord.setStatus(failedRows == 0 ? "SUCCESS" : (successRows > 0 ? "PARTIAL" : "FAILED"));
            importRecord.setCreateBy(getUsername());
            importRecord.setCreateTime(new Date());
            importRecordService.insertImportRecord(importRecord);

            result.put("success", true);
            result.put("tableName", tableName);
            result.put("totalRows", totalRows);
            result.put("successRows", successRows);
            result.put("failedRows", failedRows);
            result.put("message", String.format("成功导入 %d 条数据，失败 %d 条", successRows, failedRows));
        }
        catch (Exception e)
        {
            log.error("处理解析结果失败", e);
            result.put("message", "处理解析结果失败: " + e.getMessage());
        }

        return result;
    }

    /**
     * 验证文件类型
     */
    private boolean isValidFileType(String fileExt)
    {
        return ".xlsx".equals(fileExt) || ".xls".equals(fileExt) || ".pdf".equals(fileExt) || ".docx".equals(fileExt)
            || ".jpg".equals(fileExt) || ".jpeg".equals(fileExt) || ".png".equals(fileExt);
    }

    /**
     * 查询导入记录列表
     */
    @PreAuthorize("@ss.hasPermi('agriculture:import:list')")
    @GetMapping("/records")
    public TableDataInfo list(ImportRecord importRecord)
    {
        startPage();
        List<ImportRecord> list = importRecordService.selectImportRecordList(importRecord);
        return getDataTable(list);
    }

    /**
     * 获取导入记录详细信息
     */
    @PreAuthorize("@ss.hasPermi('agriculture:import:query')")
    @GetMapping("/records/{id}")
    public AjaxResult getInfo(@PathVariable("id") Long id)
    {
        return AjaxResult.success(importRecordService.selectImportRecordById(id));
    }

    /**
     * 删除导入记录
     */
    @PreAuthorize("@ss.hasPermi('agriculture:import:remove')")
    @Log(title = "导入记录", businessType = BusinessType.DELETE)
    @DeleteMapping("/records/{ids}")
    public AjaxResult remove(@PathVariable Long[] ids)
    {
        return toAjax(importRecordService.deleteImportRecordByIds(ids));
    }
}
