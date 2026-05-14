package com.frog.livestock.mapper;

import java.util.List;
import com.frog.livestock.domain.LivestockTask;

/**
 * 养殖任务Mapper接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface LivestockTaskMapper
{
    public LivestockTask selectLivestockTaskByTaskId(Long taskId);

    public List<LivestockTask> selectLivestockTaskList(LivestockTask livestockTask);

    public int insertLivestockTask(LivestockTask livestockTask);

    public int updateLivestockTask(LivestockTask livestockTask);

    public int deleteLivestockTaskByTaskId(Long taskId);

    public int deleteLivestockTaskByTaskIds(Long[] taskIds);
}
