package com.frog.forestry.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 林业任务对象 forestry_task
 *
 * @author frog
 * @date 2026-04-14
 */
public class ForestryTask extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 任务ID */
    private Long taskId;

    /** 批次ID */
    @Excel(name = "批次ID")
    private Long batchId;

    /** 任务名称 */
    @Excel(name = "任务名称")
    private String taskName;

    /** 任务类型 */
    @Excel(name = "任务类型")
    private String taskType;

    /** 任务负责人 */
    @Excel(name = "任务负责人")
    private Long taskHead;

    /** 计划开始日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "计划开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date planStart;

    /** 计划结束日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "计划结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date planFinish;

    /** 实际开始日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "实际开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date actualStart;

    /** 实际结束日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "实际结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date actualFinish;

    /** 作业面积 */
    @Excel(name = "作业面积")
    private BigDecimal workArea;

    /** 状态 */
    @Excel(name = "状态")
    private String status;

    public void setTaskId(Long taskId)
    {
        this.taskId = taskId;
    }

    public Long getTaskId()
    {
        return taskId;
    }
    public void setBatchId(Long batchId)
    {
        this.batchId = batchId;
    }

    public Long getBatchId()
    {
        return batchId;
    }
    public void setTaskName(String taskName)
    {
        this.taskName = taskName;
    }

    public String getTaskName()
    {
        return taskName;
    }
    public void setTaskType(String taskType)
    {
        this.taskType = taskType;
    }

    public String getTaskType()
    {
        return taskType;
    }
    public void setTaskHead(Long taskHead)
    {
        this.taskHead = taskHead;
    }

    public Long getTaskHead()
    {
        return taskHead;
    }
    public void setPlanStart(Date planStart)
    {
        this.planStart = planStart;
    }

    public Date getPlanStart()
    {
        return planStart;
    }
    public void setPlanFinish(Date planFinish)
    {
        this.planFinish = planFinish;
    }

    public Date getPlanFinish()
    {
        return planFinish;
    }
    public void setActualStart(Date actualStart)
    {
        this.actualStart = actualStart;
    }

    public Date getActualStart()
    {
        return actualStart;
    }
    public void setActualFinish(Date actualFinish)
    {
        this.actualFinish = actualFinish;
    }

    public Date getActualFinish()
    {
        return actualFinish;
    }
    public void setWorkArea(BigDecimal workArea)
    {
        this.workArea = workArea;
    }

    public BigDecimal getWorkArea()
    {
        return workArea;
    }
    public void setStatus(String status)
    {
        this.status = status;
    }

    public String getStatus()
    {
        return status;
    }

    @Override
    public String toString() {
        return new ToStringBuilder(this,ToStringStyle.MULTI_LINE_STYLE)
            .append("taskId", getTaskId())
            .append("batchId", getBatchId())
            .append("taskName", getTaskName())
            .append("taskType", getTaskType())
            .append("taskHead", getTaskHead())
            .append("planStart", getPlanStart())
            .append("planFinish", getPlanFinish())
            .append("actualStart", getActualStart())
            .append("actualFinish", getActualFinish())
            .append("workArea", getWorkArea())
            .append("remark", getRemark())
            .append("status", getStatus())
            .append("createBy", getCreateBy())
            .append("createTime", getCreateTime())
            .append("updateBy", getUpdateBy())
            .append("updateTime", getUpdateTime())
            .toString();
    }
}
