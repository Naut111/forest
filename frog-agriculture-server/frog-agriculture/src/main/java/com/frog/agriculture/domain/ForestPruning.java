package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestPruning extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long pruningId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "修枝类型")
    private String pruningType;

    @Excel(name = "修枝高度（m）")
    private BigDecimal pruningHeight;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date startDate;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date endDate;

    @Excel(name = "使用工具")
    private String toolType;

    @Excel(name = "作业人员")
    private String operatorName;

    @Excel(name = "联系电话")
    private String operatorPhone;

    @Excel(name = "监管人员")
    private String supervisorName;

    @Excel(name = "现场照片")
    private String pruningImages;

    @Excel(name = "实际面积（亩）")
    private BigDecimal actualArea;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setPruningId(Long pruningId) { this.pruningId = pruningId; }
    public Long getPruningId() { return pruningId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setPruningType(String pruningType) { this.pruningType = pruningType; }
    public String getPruningType() { return pruningType; }
    public void setPruningHeight(BigDecimal pruningHeight) { this.pruningHeight = pruningHeight; }
    public BigDecimal getPruningHeight() { return pruningHeight; }
    public void setStartDate(Date startDate) { this.startDate = startDate; }
    public Date getStartDate() { return startDate; }
    public void setEndDate(Date endDate) { this.endDate = endDate; }
    public Date getEndDate() { return endDate; }
    public void setToolType(String toolType) { this.toolType = toolType; }
    public String getToolType() { return toolType; }
    public void setOperatorName(String operatorName) { this.operatorName = operatorName; }
    public String getOperatorName() { return operatorName; }
    public void setOperatorPhone(String operatorPhone) { this.operatorPhone = operatorPhone; }
    public String getOperatorPhone() { return operatorPhone; }
    public void setSupervisorName(String supervisorName) { this.supervisorName = supervisorName; }
    public String getSupervisorName() { return supervisorName; }
    public void setPruningImages(String pruningImages) { this.pruningImages = pruningImages; }
    public String getPruningImages() { return pruningImages; }
    public void setActualArea(BigDecimal actualArea) { this.actualArea = actualArea; }
    public BigDecimal getActualArea() { return actualArea; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("pruningId", getPruningId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("pruningType", getPruningType())
            .append("pruningHeight", getPruningHeight())
            .append("startDate", getStartDate())
            .append("endDate", getEndDate())
            .append("toolType", getToolType())
            .append("operatorName", getOperatorName())
            .append("operatorPhone", getOperatorPhone())
            .append("supervisorName", getSupervisorName())
            .append("pruningImages", getPruningImages())
            .append("actualArea", getActualArea())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}