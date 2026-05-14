package com.frog.web.controller.system;

import java.util.List;
import java.util.UUID;
import javax.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import com.frog.common.annotation.Log;
import com.frog.common.core.controller.BaseController;
import com.frog.common.core.domain.AjaxResult;
import com.frog.common.core.page.TableDataInfo;
import com.frog.common.enums.BusinessType;
import com.frog.common.utils.StringUtils;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.system.domain.SysCompany;
import com.frog.system.service.ISysCompanyService;

/**
 * 企业信息操作处理
 *
 * @author frog
 */
@RestController
@RequestMapping("/system/company")
public class SysCompanyController extends BaseController
{
    @Autowired
    private ISysCompanyService companyService;

    /**
     * 获取企业列表
     */
    @PreAuthorize("@ss.hasPermi('system:company:list')")
    @GetMapping("/list")
    public TableDataInfo list(SysCompany company)
    {
        startPage();
        List<SysCompany> list = companyService.selectCompanyList(company);
        return getDataTable(list);
    }

    /**
     * 导出企业列表
     */
    @Log(title = "企业管理", businessType = BusinessType.EXPORT)
    @PreAuthorize("@ss.hasPermi('system:company:export')")
    @PostMapping("/export")
    public void export(HttpServletResponse response, SysCompany company)
    {
        List<SysCompany> list = companyService.selectCompanyList(company);
        ExcelUtil<SysCompany> util = new ExcelUtil<SysCompany>(SysCompany.class);
        util.exportExcel(response, list, "企业数据");
    }

    /**
     * 根据企业编号获取详细信息
     */
    @PreAuthorize("@ss.hasPermi('system:company:query')")
    @GetMapping(value = "/{companyId}")
    public AjaxResult getInfo(@PathVariable Long companyId)
    {
        return AjaxResult.success(companyService.selectCompanyById(companyId));
    }

    /**
     * 新增企业
     */
    @PreAuthorize("@ss.hasPermi('system:company:add')")
    @Log(title = "企业管理", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@Validated @RequestBody SysCompany company)
    {
        if (StringUtils.isEmpty(company.getCompanyCode()))
        {
            company.setCompanyCode(UUID.randomUUID().toString().replaceAll("-", "").substring(0, 16).toUpperCase());
        }
        company.setCreateBy(getUsername());
        return toAjax(companyService.insertCompany(company));
    }

    /**
     * 修改企业
     */
    @PreAuthorize("@ss.hasPermi('system:company:edit')")
    @Log(title = "企业管理", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@Validated @RequestBody SysCompany company)
    {
        company.setUpdateBy(getUsername());
        return toAjax(companyService.updateCompany(company));
    }

    /**
     * 删除企业
     */
    @PreAuthorize("@ss.hasPermi('system:company:remove')")
    @Log(title = "企业管理", businessType = BusinessType.DELETE)
    @DeleteMapping("/{companyIds}")
    public AjaxResult remove(@PathVariable Long[] companyIds)
    {
        return toAjax(companyService.deleteCompanyByIds(companyIds));
    }

    /**
     * 获取所有企业列表（下拉选择用，不分页）
     */
    @GetMapping("/all")
    public AjaxResult all()
    {
        List<SysCompany> companies = companyService.selectCompanyList(new SysCompany());
        return AjaxResult.success(companies);
    }
}
