package com.frog.forestry.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.forestry.mapper.ForestryTaskMapper;
import com.frog.forestry.domain.ForestryTask;
import com.frog.forestry.service.IForestryTaskService;
import com.frog.common.annotation.TenantScope;

/**
 * 林业任务Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class ForestryTaskServiceImpl implements IForestryTaskService
{
    @Autowired
    private ForestryTaskMapper forestryTaskMapper;

    @Override
    public ForestryTask selectForestryTaskByTaskId(Long taskId)
    {
        return forestryTaskMapper.selectForestryTaskByTaskId(taskId);
    }

    @TenantScope
    @Override
    public List<ForestryTask> selectForestryTaskList(ForestryTask forestryTask)
    {
        return forestryTaskMapper.selectForestryTaskList(forestryTask);
    }

    @Override
    public int insertForestryTask(ForestryTask forestryTask)
    {
        forestryTask.setCreateBy(SecurityUtils.getUserId().toString());
        forestryTask.setCreateTime(DateUtils.getNowDate());
        return forestryTaskMapper.insertForestryTask(forestryTask);
    }

    @Override
    public int updateForestryTask(ForestryTask forestryTask)
    {
        forestryTask.setUpdateBy(SecurityUtils.getUserId().toString());
        forestryTask.setUpdateTime(DateUtils.getNowDate());
        return forestryTaskMapper.updateForestryTask(forestryTask);
    }

    @Override
    public int deleteForestryTaskByTaskIds(Long[] taskIds)
    {
        return forestryTaskMapper.deleteForestryTaskByTaskIds(taskIds);
    }

    @Override
    public int deleteForestryTaskByTaskId(Long taskId)
    {
        return forestryTaskMapper.deleteForestryTaskByTaskId(taskId);
    }
}
