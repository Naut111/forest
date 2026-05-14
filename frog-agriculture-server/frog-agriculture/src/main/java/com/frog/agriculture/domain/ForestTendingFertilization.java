package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestTendingFertilization extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long tendingId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "抚育类型")
    private String tendingType;

    @Excel(name = "抚育方式")
    private String tendingMethod;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "作业开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date operationDateStart;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "作业结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date operationDateEnd;

    @Excel(name = "肥料类型")
    private String fertilizerType;

    @Excel(name = "用肥量（斤/亩）")
    private BigDecimal fertilizerAmount;

    @Excel(name = "施肥方式")
    private String fertilizationMethod;

    @Excel(name = "灌溉量（吨/亩）")
    private BigDecimal irrigationAmount;

    @Excel(name = "作业人员")
    private String operatorName;

    @Excel(name = "联系电话")
    private String operatorPhone;

    @Excel(name = "监管人员")
    private String supervisorName;

    @Excel(name = "现场照片")
    private String tendingImages;

    @Excel(name = "实际面积（亩）")
    private BigDecimal actualArea;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setTendingId(Long tendingId) { this.tendingId = tendingId; }
    public Long getTendingId() { return tendingId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setTendingType(String tendingType) { this.tendingType = tendingType; }
    public String getTendingType() { return tendingType; }
    public void setTendingMethod(String tendingMethod) { this.tendingMethod = tendingMethod; }
    public String getTendingMethod() { return tendingMethod; }
    public void setOperationDateStart(Date operationDateStart) { this.operationDateStart = operationDateStart; }
    public Date getOperationDateStart() { return operationDateStart; }
    public void setOperationDateEnd(Date operationDateEnd) { this.operationDateEnd = operationDateEnd; }
    public Date getOperationDateEnd() { return operationDateEnd; }
    public void setFertilizerType(String fertilizerType) { this.fertilizerType = fertilizerType; }
    public String getFertilizerType() { return fertilizerType; }
    public void setFertilizerAmount(BigDecimal fertilizerAmount) { this.fertilizerAmount = fertilizerAmount; }
    public BigDecimal getFertilizerAmount() { return fertilizerAmount; }
    public void setFertilizationMethod(String fertilizationMethod) { this.fertilizationMethod = fertilizationMethod; }
    public String getFertilizationMethod() { return fertilizationMethod; }
    public void setIrrigationAmount(BigDecimal irrigationAmount) { this.irrigationAmount = irrigationAmount; }
    public BigDecimal getIrrigationAmount() { return irrigationAmount; }
    public void setOperatorName(String operatorName) { this.operatorName = operatorName; }
    public String getOperatorName() { return operatorName; }
    public void setOperatorPhone(String operatorPhone) { this.operatorPhone = operatorPhone; }
    public String getOperatorPhone() { return operatorPhone; }
    public void setSupervisorName(String supervisorName) { this.supervisorName = supervisorName; }
    public String getSupervisorName() { return supervisorName; }
    public void setTendingImages(String tendingImages) { this.tendingImages = tendingImages; }
    public String getTendingImages() { return tendingImages; }
    public void setActualArea(BigDecimal actualArea) { this.actualArea = actualArea; }
    public BigDecimal getActualArea() { return actualArea; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("tendingId", getTendingId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("tendingType", getTendingType())
            .append("tendingMethod", getTendingMethod())
            .append("operationDateStart", getOperationDateStart())
            .append("operationDateEnd", getOperationDateEnd())
            .append("fertilizerType", getFertilizerType())
            .append("fertilizerAmount", getFertilizerAmount())
            .append("fertilizationMethod", getFertilizationMethod())
            .append("irrigationAmount", getIrrigationAmount())
            .append("operatorName", getOperatorName())
            .append("operatorPhone", getOperatorPhone())
            .append("supervisorName", getSupervisorName())
            .append("tendingImages", getTendingImages())
            .append("actualArea", getActualArea())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}