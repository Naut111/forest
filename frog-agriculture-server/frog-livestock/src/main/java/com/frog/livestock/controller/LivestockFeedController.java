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
import com.frog.livestock.domain.LivestockFeed;
import com.frog.livestock.service.ILivestockFeedService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 饲料Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/livestock/feed")
public class LivestockFeedController extends BaseController
{
    @Autowired
    private ILivestockFeedService livestockFeedService;

    /**
     * 查询饲料列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:feed:list')")
    @GetMapping("/list")
    public TableDataInfo list(LivestockFeed livestockFeed)
    {
        startPage();
        List<LivestockFeed> list = livestockFeedService.selectLivestockFeedList(livestockFeed);
        return getDataTable(list);
    }

    /**
     * 导出饲料列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:feed:export')")
    @Log(title = "饲料", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, LivestockFeed livestockFeed)
    {
        List<LivestockFeed> list = livestockFeedService.selectLivestockFeedList(livestockFeed);
        ExcelUtil<LivestockFeed> util = new ExcelUtil<LivestockFeed>(LivestockFeed.class);
        util.exportExcel(response, list, "饲料数据");
    }

    /**
     * 获取饲料详细信息
     */
    @PreAuthorize("@ss.hasPermi('livestock:feed:query')")
    @GetMapping(value = "/{feedId}")
    public AjaxResult getInfo(@PathVariable("feedId") Long feedId)
    {
        return AjaxResult.success(livestockFeedService.selectLivestockFeedByFeedId(feedId));
    }

    /**
     * 新增饲料
     */
    @PreAuthorize("@ss.hasPermi('livestock:feed:add')")
    @Log(title = "饲料", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody LivestockFeed livestockFeed)
    {
        return toAjax(livestockFeedService.insertLivestockFeed(livestockFeed));
    }

    /**
     * 修改饲料
     */
    @PreAuthorize("@ss.hasPermi('livestock:feed:edit')")
    @Log(title = "饲料", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody LivestockFeed livestockFeed)
    {
        return toAjax(livestockFeedService.updateLivestockFeed(livestockFeed));
    }

    /**
     * 删除饲料
     */
    @PreAuthorize("@ss.hasPermi('livestock:feed:remove')")
    @Log(title = "饲料", businessType = BusinessType.DELETE)
	@DeleteMapping("/{feedIds}")
    public AjaxResult remove(@PathVariable Long[] feedIds)
    {
        return toAjax(livestockFeedService.deleteLivestockFeedByFeedIds(feedIds));
    }
}
