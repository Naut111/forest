package com.frog.livestock.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.livestock.mapper.LivestockTaskMapper;
import com.frog.livestock.domain.LivestockTask;
import com.frog.livestock.service.ILivestockTaskService;
import com.frog.common.annotation.TenantScope;

/**
 * 养殖任务Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class LivestockTaskServiceImpl implements ILivestockTaskService
{
    @Autowired
    private LivestockTaskMapper livestockTaskMapper;

    @Override
    public LivestockTask selectLivestockTaskByTaskId(Long taskId)
    {
        return livestockTaskMapper.selectLivestockTaskByTaskId(taskId);
    }

    @TenantScope
    @Override
    public List<LivestockTask> selectLivestockTaskList(LivestockTask livestockTask)
    {
        return livestockTaskMapper.selectLivestockTaskList(livestockTask);
    }

    @Override
    public int insertLivestockTask(LivestockTask livestockTask)
    {
        livestockTask.setCreateBy(SecurityUtils.getUserId().toString());
        livestockTask.setCreateTime(DateUtils.getNowDate());
        return livestockTaskMapper.insertLivestockTask(livestockTask);
    }

    @Override
    public int updateLivestockTask(LivestockTask livestockTask)
    {
        livestockTask.setUpdateBy(SecurityUtils.getUserId().toString());
        livestockTask.setUpdateTime(DateUtils.getNowDate());
        return livestockTaskMapper.updateLivestockTask(livestockTask);
    }

    @Override
    public int deleteLivestockTaskByTaskIds(Long[] taskIds)
    {
        return livestockTaskMapper.deleteLivestockTaskByTaskIds(taskIds);
    }

    @Override
    public int deleteLivestockTaskByTaskId(Long taskId)
    {
        return livestockTaskMapper.deleteLivestockTaskByTaskId(taskId);
    }
}
