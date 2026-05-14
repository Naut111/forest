package com.frog.livestock.service;

import java.util.List;
import com.frog.livestock.domain.LivestockTask;

/**
 * 养殖任务Service接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface ILivestockTaskService
{
    public LivestockTask selectLivestockTaskByTaskId(Long taskId);

    public List<LivestockTask> selectLivestockTaskList(LivestockTask livestockTask);

    public int insertLivestockTask(LivestockTask livestockTask);

    public int updateLivestockTask(LivestockTask livestockTask);

    public int deleteLivestockTaskByTaskIds(Long[] taskIds);

    public int deleteLivestockTaskByTaskId(Long taskId);
}
