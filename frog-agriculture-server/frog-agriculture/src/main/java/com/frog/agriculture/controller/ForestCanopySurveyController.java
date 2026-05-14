package com.frog.agriculture.controller;

import java.util.List;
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
import com.frog.agriculture.domain.ForestCanopySurvey;
import com.frog.agriculture.service.IForestCanopySurveyService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestCanopySurvey")
public class ForestCanopySurveyController extends BaseController
{
    @Autowired
    private IForestCanopySurveyService forestCanopySurveyService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestCanopySurvey:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestCanopySurvey forestCanopySurvey)
    {
        startPage();
        List<ForestCanopySurvey> list = forestCanopySurveyService.selectForestCanopySurveyList(forestCanopySurvey);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestCanopySurvey:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestCanopySurvey data = forestCanopySurveyService.selectForestCanopySurveyByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestCanopySurvey:query')")
    @GetMapping(value = "/{surveyId}")
    public AjaxResult getInfo(@PathVariable("surveyId") Long surveyId)
    {
        return AjaxResult.success(forestCanopySurveyService.selectForestCanopySurveyById(surveyId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestCanopySurvey:add')")
    @Log(title = "郁闭度调查", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestCanopySurvey forestCanopySurvey)
    {
        return toAjax(forestCanopySurveyService.insertForestCanopySurvey(forestCanopySurvey));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestCanopySurvey:edit')")
    @Log(title = "郁闭度调查", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestCanopySurvey forestCanopySurvey)
    {
        return toAjax(forestCanopySurveyService.updateForestCanopySurvey(forestCanopySurvey));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestCanopySurvey:remove')")
    @Log(title = "郁闭度调查", businessType = BusinessType.DELETE)
    @DeleteMapping("/{surveyIds}")
    public AjaxResult remove(@PathVariable Long[] surveyIds)
    {
        return toAjax(forestCanopySurveyService.deleteForestCanopySurveyByIds(surveyIds));
    }
}