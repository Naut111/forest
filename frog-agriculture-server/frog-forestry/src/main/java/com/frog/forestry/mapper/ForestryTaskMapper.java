package com.frog.forestry.mapper;

import java.util.List;
import com.frog.forestry.domain.ForestryTask;

/**
 * 林业任务Mapper接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface ForestryTaskMapper
{
    public ForestryTask selectForestryTaskByTaskId(Long taskId);

    public List<ForestryTask> selectForestryTaskList(ForestryTask forestryTask);

    public int insertForestryTask(ForestryTask forestryTask);

    public int updateForestryTask(ForestryTask forestryTask);

    public int deleteForestryTaskByTaskId(Long taskId);

    public int deleteForestryTaskByTaskIds(Long[] taskIds);
}
