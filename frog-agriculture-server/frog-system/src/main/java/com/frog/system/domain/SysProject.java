package com.frog.system.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.annotation.Excel.ColumnType;
import com.frog.common.core.domain.BaseEntity;

/**
 * 项目信息表 sys_project
 *
 * @author frog
 */
public class SysProject extends BaseEntity
{
    private static final long serialVersionUID = 1L;

    /** 项目ID */
    @Excel(name = "项目ID", cellType = ColumnType.NUMERIC)
    private Long projectId;

    /** 企业ID */
    @Excel(name = "企业ID", cellType = ColumnType.NUMERIC)
    private Long companyId;

    /** 项目名称 */
    @Excel(name = "项目名称")
    private String projectName;

    /** 项目编码 */
    @Excel(name = "项目编码")
    private String projectCode;

    /** 行业类型 */
    @Excel(name = "行业类型")
    private String industryType;

    /** 项目所在地 */
    @Excel(name = "项目所在地")
    private String projectLocation;

    /** 项目面积 */
    @Excel(name = "项目面积")
    private BigDecimal projectArea;

    /** 项目坐标 */
    private String projectCoordinate;

    /** 项目负责人 */
    @Excel(name = "项目负责人", cellType = ColumnType.NUMERIC)
    private Long projectHead;

    /** 开始日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date startDate;

    /** 结束日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date endDate;

    /** 状态（0正常 1停用） */
    @Excel(name = "状态", readConverterExp = "0=正常,1=停用")
    private String status;

    /** 显示顺序 */
    private Integer orderNum;

    /** 删除标志（0代表存在 2代表删除） */
    private String delFlag;

    public Long getProjectId()
    {
        return projectId;
    }

    public void setProjectId(Long projectId)
    {
        this.projectId = projectId;
    }

    public Long getCompanyId()
    {
        return companyId;
    }

    public void setCompanyId(Long companyId)
    {
        this.companyId = companyId;
    }

    public String getProjectName()
    {
        return projectName;
    }

    public void setProjectName(String projectName)
    {
        this.projectName = projectName;
    }

    public String getProjectCode()
    {
        return projectCode;
    }

    public void setProjectCode(String projectCode)
    {
        this.projectCode = projectCode;
    }

    public String getIndustryType()
    {
        return industryType;
    }

    public void setIndustryType(String industryType)
    {
        this.industryType = industryType;
    }

    public String getProjectLocation()
    {
        return projectLocation;
    }

    public void setProjectLocation(String projectLocation)
    {
        this.projectLocation = projectLocation;
    }

    public BigDecimal getProjectArea()
    {
        return projectArea;
    }

    public void setProjectArea(BigDecimal projectArea)
    {
        this.projectArea = projectArea;
    }

    public String getProjectCoordinate()
    {
        return projectCoordinate;
    }

    public void setProjectCoordinate(String projectCoordinate)
    {
        this.projectCoordinate = projectCoordinate;
    }

    public Long getProjectHead()
    {
        return projectHead;
    }

    public void setProjectHead(Long projectHead)
    {
        this.projectHead = projectHead;
    }

    public Date getStartDate()
    {
        return startDate;
    }

    public void setStartDate(Date startDate)
    {
        this.startDate = startDate;
    }

    public Date getEndDate()
    {
        return endDate;
    }

    public void setEndDate(Date endDate)
    {
        this.endDate = endDate;
    }

    public String getStatus()
    {
        return status;
    }

    public void setStatus(String status)
    {
        this.status = status;
    }

    public Integer getOrderNum()
    {
        return orderNum;
    }

    public void setOrderNum(Integer orderNum)
    {
        this.orderNum = orderNum;
    }

    public String getDelFlag()
    {
        return delFlag;
    }

    public void setDelFlag(String delFlag)
    {
        this.delFlag = delFlag;
    }

    @Override
    public String toString() {
        return new ToStringBuilder(this,ToStringStyle.MULTI_LINE_STYLE)
            .append("projectId", getProjectId())
            .append("companyId", getCompanyId())
            .append("projectName", getProjectName())
            .append("projectCode", getProjectCode())
            .append("industryType", getIndustryType())
            .append("projectLocation", getProjectLocation())
            .append("projectArea", getProjectArea())
            .append("projectCoordinate", getProjectCoordinate())
            .append("projectHead", getProjectHead())
            .append("startDate", getStartDate())
            .append("endDate", getEndDate())
            .append("status", getStatus())
            .append("orderNum", getOrderNum())
            .append("delFlag", getDelFlag())
            .append("createBy", getCreateBy())
            .append("createTime", getCreateTime())
            .append("updateBy", getUpdateBy())
            .append("updateTime", getUpdateTime())
            .append("remark", getRemark())
            .toString();
    }
}
