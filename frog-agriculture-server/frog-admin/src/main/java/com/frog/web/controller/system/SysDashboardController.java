package com.frog.web.controller.system;

import com.frog.common.core.controller.BaseController;
import com.frog.common.core.domain.AjaxResult;
import com.frog.system.domain.SysCompany;
import com.frog.system.domain.SysProject;
import com.frog.system.service.ISysCompanyService;
import com.frog.system.service.ISysProjectService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * 平台管理员仪表盘
 */
@RestController
@RequestMapping("/system/dashboard")
public class SysDashboardController extends BaseController
{
    @Autowired
    private ISysCompanyService companyService;

    @Autowired
    private ISysProjectService projectService;

    /**
     * 获取平台概览数据
     */
    @GetMapping("/overview")
    public AjaxResult overview()
    {
        // 企业列表
        List<SysCompany> companies = companyService.selectCompanyList(new SysCompany());

        // 项目列表
        List<SysProject> projects = projectService.selectProjectList(new SysProject());

        // 按行业分组统计
        Map<String, Long> industryCount = companies.stream()
                .collect(Collectors.groupingBy(
                        c -> c.getIndustryType() != null ? c.getIndustryType() : "unknown",
                        Collectors.counting()));

        // 按企业分组项目数
        Map<Long, Long> projectsByCompany = projects.stream()
                .collect(Collectors.groupingBy(
                        p -> p.getCompanyId() != null ? p.getCompanyId() : 0L,
                        Collectors.counting()));

        // 企业详情列表（含项目数）
        List<Map<String, Object>> companyList = companies.stream().map(c -> {
            Map<String, Object> m = new HashMap<>();
            m.put("companyId", c.getCompanyId());
            m.put("companyName", c.getCompanyName());
            m.put("companyShortName", c.getCompanyShortName());
            m.put("industryType", c.getIndustryType());
            m.put("contactPerson", c.getContactPerson());
            m.put("contactPhone", c.getContactPhone());
            m.put("companyStatus", c.getCompanyStatus());
            m.put("createTime", c.getCreateTime());
            m.put("projectCount", projectsByCompany.getOrDefault(c.getCompanyId(), 0L));
            return m;
        }).collect(Collectors.toList());

        Map<String, Object> result = new HashMap<>();
        result.put("totalCompanies", companies.size());
        result.put("totalProjects", projects.size());
        result.put("industryCount", industryCount);
        result.put("companyList", companyList);
        result.put("projectList", projects);

        // 行业中文标签
        Map<String, String> industryLabels = new HashMap<>();
        industryLabels.put("agriculture", "农业");
        industryLabels.put("forestry", "林业");
        industryLabels.put("livestock", "畜牧业");
        result.put("industryLabels", industryLabels);

        return AjaxResult.success(result);
    }
}
