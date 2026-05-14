package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestSitePreparation extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long preparationId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "穴规格")
    private String holeSpec;

    @Excel(name = "穴密度（穴/亩）")
    private Integer holeDensity;

    @Excel(name = "总穴数")
    private Integer totalHoles;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date startDate;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date endDate;

    @Excel(name = "基肥类型")
    private String baseFertilizerType;

    @Excel(name = "基肥用量（斤/穴）")
    private BigDecimal baseFertilizerAmount;

    @Excel(name = "回填土方式")
    private String backfillSoil;

    @Excel(name = "作业人员")
    private String operatorName;

    @Excel(name = "联系电话")
    private String operatorPhone;

    @Excel(name = "监管人员")
    private String supervisorName;

    @Excel(name = "现场照片")
    private String preparationImages;

    @Excel(name = "实际面积（亩）")
    private BigDecimal actualArea;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setPreparationId(Long preparationId) { this.preparationId = preparationId; }
    public Long getPreparationId() { return preparationId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setHoleSpec(String holeSpec) { this.holeSpec = holeSpec; }
    public String getHoleSpec() { return holeSpec; }
    public void setHoleDensity(Integer holeDensity) { this.holeDensity = holeDensity; }
    public Integer getHoleDensity() { return holeDensity; }
    public void setTotalHoles(Integer totalHoles) { this.totalHoles = totalHoles; }
    public Integer getTotalHoles() { return totalHoles; }
    public void setStartDate(Date startDate) { this.startDate = startDate; }
    public Date getStartDate() { return startDate; }
    public void setEndDate(Date endDate) { this.endDate = endDate; }
    public Date getEndDate() { return endDate; }
    public void setBaseFertilizerType(String baseFertilizerType) { this.baseFertilizerType = baseFertilizerType; }
    public String getBaseFertilizerType() { return baseFertilizerType; }
    public void setBaseFertilizerAmount(BigDecimal baseFertilizerAmount) { this.baseFertilizerAmount = baseFertilizerAmount; }
    public BigDecimal getBaseFertilizerAmount() { return baseFertilizerAmount; }
    public void setBackfillSoil(String backfillSoil) { this.backfillSoil = backfillSoil; }
    public String getBackfillSoil() { return backfillSoil; }
    public void setOperatorName(String operatorName) { this.operatorName = operatorName; }
    public String getOperatorName() { return operatorName; }
    public void setOperatorPhone(String operatorPhone) { this.operatorPhone = operatorPhone; }
    public String getOperatorPhone() { return operatorPhone; }
    public void setSupervisorName(String supervisorName) { this.supervisorName = supervisorName; }
    public String getSupervisorName() { return supervisorName; }
    public void setPreparationImages(String preparationImages) { this.preparationImages = preparationImages; }
    public String getPreparationImages() { return preparationImages; }
    public void setActualArea(BigDecimal actualArea) { this.actualArea = actualArea; }
    public BigDecimal getActualArea() { return actualArea; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("preparationId", getPreparationId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("holeSpec", getHoleSpec())
            .append("holeDensity", getHoleDensity())
            .append("totalHoles", getTotalHoles())
            .append("startDate", getStartDate())
            .append("endDate", getEndDate())
            .append("baseFertilizerType", getBaseFertilizerType())
            .append("baseFertilizerAmount", getBaseFertilizerAmount())
            .append("backfillSoil", getBackfillSoil())
            .append("operatorName", getOperatorName())
            .append("operatorPhone", getOperatorPhone())
            .append("supervisorName", getSupervisorName())
            .append("preparationImages", getPreparationImages())
            .append("actualArea", getActualArea())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}