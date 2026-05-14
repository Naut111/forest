package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestHarvestRecord extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long harvestId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "采伐类型")
    private String harvestType;

    @Excel(name = "采伐方式")
    private String harvestMethod;

    @Excel(name = "采伐面积（亩）")
    private BigDecimal harvestArea;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "采伐开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date harvestStartDate;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "采伐结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date harvestEndDate;

    @Excel(name = "采伐株数")
    private Integer harvestedTrees;

    @Excel(name = "采伐蓄积（m³）")
    private BigDecimal totalVolume;

    @Excel(name = "出材量（m³）")
    private BigDecimal timberOutput;

    @Excel(name = "出材率（%）")
    private BigDecimal outputRate;

    @Excel(name = "采伐剩余物处理")
    private String residueTreatment;

    @Excel(name = "作业人员")
    private String operatorName;

    @Excel(name = "联系电话")
    private String operatorPhone;

    @Excel(name = "监管人员")
    private String supervisorName;

    @Excel(name = "现场照片")
    private String harvestImages;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setHarvestId(Long harvestId) { this.harvestId = harvestId; }
    public Long getHarvestId() { return harvestId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setHarvestType(String harvestType) { this.harvestType = harvestType; }
    public String getHarvestType() { return harvestType; }
    public void setHarvestMethod(String harvestMethod) { this.harvestMethod = harvestMethod; }
    public String getHarvestMethod() { return harvestMethod; }
    public void setHarvestArea(BigDecimal harvestArea) { this.harvestArea = harvestArea; }
    public BigDecimal getHarvestArea() { return harvestArea; }
    public void setHarvestStartDate(Date harvestStartDate) { this.harvestStartDate = harvestStartDate; }
    public Date getHarvestStartDate() { return harvestStartDate; }
    public void setHarvestEndDate(Date harvestEndDate) { this.harvestEndDate = harvestEndDate; }
    public Date getHarvestEndDate() { return harvestEndDate; }
    public void setHarvestedTrees(Integer harvestedTrees) { this.harvestedTrees = harvestedTrees; }
    public Integer getHarvestedTrees() { return harvestedTrees; }
    public void setTotalVolume(BigDecimal totalVolume) { this.totalVolume = totalVolume; }
    public BigDecimal getTotalVolume() { return totalVolume; }
    public void setTimberOutput(BigDecimal timberOutput) { this.timberOutput = timberOutput; }
    public BigDecimal getTimberOutput() { return timberOutput; }
    public void setOutputRate(BigDecimal outputRate) { this.outputRate = outputRate; }
    public BigDecimal getOutputRate() { return outputRate; }
    public void setResidueTreatment(String residueTreatment) { this.residueTreatment = residueTreatment; }
    public String getResidueTreatment() { return residueTreatment; }
    public void setOperatorName(String operatorName) { this.operatorName = operatorName; }
    public String getOperatorName() { return operatorName; }
    public void setOperatorPhone(String operatorPhone) { this.operatorPhone = operatorPhone; }
    public String getOperatorPhone() { return operatorPhone; }
    public void setSupervisorName(String supervisorName) { this.supervisorName = supervisorName; }
    public String getSupervisorName() { return supervisorName; }
    public void setHarvestImages(String harvestImages) { this.harvestImages = harvestImages; }
    public String getHarvestImages() { return harvestImages; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("harvestId", getHarvestId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("harvestType", getHarvestType())
            .append("harvestMethod", getHarvestMethod())
            .append("harvestArea", getHarvestArea())
            .append("harvestStartDate", getHarvestStartDate())
            .append("harvestEndDate", getHarvestEndDate())
            .append("harvestedTrees", getHarvestedTrees())
            .append("totalVolume", getTotalVolume())
            .append("timberOutput", getTimberOutput())
            .append("outputRate", getOutputRate())
            .append("residueTreatment", getResidueTreatment())
            .append("operatorName", getOperatorName())
            .append("operatorPhone", getOperatorPhone())
            .append("supervisorName", getSupervisorName())
            .append("harvestImages", getHarvestImages())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}