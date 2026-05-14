package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestLandClearing extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long clearingId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "清理方式")
    private String clearingMethod;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date startDate;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date endDate;

    @Excel(name = "清理面积（亩）")
    private BigDecimal clearingArea;

    @Excel(name = "作业人员")
    private String operatorName;

    @Excel(name = "联系电话")
    private String operatorPhone;

    @Excel(name = "监管人员")
    private String supervisorName;

    @Excel(name = "现场照片")
    private String clearingImages;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setClearingId(Long clearingId) { this.clearingId = clearingId; }
    public Long getClearingId() { return clearingId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setClearingMethod(String clearingMethod) { this.clearingMethod = clearingMethod; }
    public String getClearingMethod() { return clearingMethod; }
    public void setStartDate(Date startDate) { this.startDate = startDate; }
    public Date getStartDate() { return startDate; }
    public void setEndDate(Date endDate) { this.endDate = endDate; }
    public Date getEndDate() { return endDate; }
    public void setClearingArea(BigDecimal clearingArea) { this.clearingArea = clearingArea; }
    public BigDecimal getClearingArea() { return clearingArea; }
    public void setOperatorName(String operatorName) { this.operatorName = operatorName; }
    public String getOperatorName() { return operatorName; }
    public void setOperatorPhone(String operatorPhone) { this.operatorPhone = operatorPhone; }
    public String getOperatorPhone() { return operatorPhone; }
    public void setSupervisorName(String supervisorName) { this.supervisorName = supervisorName; }
    public String getSupervisorName() { return supervisorName; }
    public void setClearingImages(String clearingImages) { this.clearingImages = clearingImages; }
    public String getClearingImages() { return clearingImages; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("clearingId", getClearingId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("clearingMethod", getClearingMethod())
            .append("startDate", getStartDate())
            .append("endDate", getEndDate())
            .append("clearingArea", getClearingArea())
            .append("operatorName", getOperatorName())
            .append("operatorPhone", getOperatorPhone())
            .append("supervisorName", getSupervisorName())
            .append("clearingImages", getClearingImages())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}