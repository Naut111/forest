package com.frog.livestock.controller;

import java.util.List;
import javax.servlet.http.HttpServletResponse;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import com.frog.common.annotation.Log;
import com.frog.common.core.controller.BaseController;
import com.frog.common.core.domain.AjaxResult;
import com.frog.common.enums.BusinessType;
import com.frog.livestock.domain.Breed;
import com.frog.livestock.service.IBreedService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 品种Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/livestock/breed")
public class BreedController extends BaseController
{
    @Autowired
    private IBreedService breedService;

    /**
     * 查询品种列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:breed:list')")
    @GetMapping("/list")
    public TableDataInfo list(Breed breed)
    {
        startPage();
        List<Breed> list = breedService.selectBreedList(breed);
        return getDataTable(list);
    }

    /**
     * 导出品种列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:breed:export')")
    @Log(title = "品种", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, Breed breed)
    {
        List<Breed> list = breedService.selectBreedList(breed);
        ExcelUtil<Breed> util = new ExcelUtil<Breed>(Breed.class);
        util.exportExcel(response, list, "品种数据");
    }

    /**
     * 获取品种详细信息
     */
    @PreAuthorize("@ss.hasPermi('livestock:breed:query')")
    @GetMapping(value = "/{breedId}")
    public AjaxResult getInfo(@PathVariable("breedId") Long breedId)
    {
        return AjaxResult.success(breedService.selectBreedByBreedId(breedId));
    }

    /**
     * 新增品种
     */
    @PreAuthorize("@ss.hasPermi('livestock:breed:add')")
    @Log(title = "品种", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody Breed breed)
    {
        return toAjax(breedService.insertBreed(breed));
    }

    /**
     * 修改品种
     */
    @PreAuthorize("@ss.hasPermi('livestock:breed:edit')")
    @Log(title = "品种", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody Breed breed)
    {
        return toAjax(breedService.updateBreed(breed));
    }

    /**
     * 删除品种
     */
    @PreAuthorize("@ss.hasPermi('livestock:breed:remove')")
    @Log(title = "品种", businessType = BusinessType.DELETE)
	@DeleteMapping("/{breedIds}")
    public AjaxResult remove(@PathVariable Long[] breedIds)
    {
        return toAjax(breedService.deleteBreedByBreedIds(breedIds));
    }
}
