package com.frog.forestry.service;

import java.util.List;
import com.frog.forestry.domain.ForestryTask;

/**
 * 林业任务Service接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface IForestryTaskService
{
    public ForestryTask selectForestryTaskByTaskId(Long taskId);

    public List<ForestryTask> selectForestryTaskList(ForestryTask forestryTask);

    public int insertForestryTask(ForestryTask forestryTask);

    public int updateForestryTask(ForestryTask forestryTask);

    public int deleteForestryTaskByTaskIds(Long[] taskIds);

    public int deleteForestryTaskByTaskId(Long taskId);
}
