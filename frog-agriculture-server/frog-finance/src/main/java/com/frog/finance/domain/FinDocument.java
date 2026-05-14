package com.frog.finance.domain;

import java.math.BigDecimal;
import java.util.Date;
import java.util.List;
import com.fasterxml.jackson.annotation.JsonFormat;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 财务单据对象 fin_document
 *
 * @author frog
 * @date 2024-01-01
 */
public class FinDocument extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 单据ID */
    private Long documentId;

    /** 项目ID */
    @Excel(name = "项目ID")
    private Long projectId;

    /** 单据类型 */
    @Excel(name = "单据类型")
    private String documentType;

    /** 单据编号 */
    @Excel(name = "单据编号")
    private String documentNumber;

    /** 标题 */
    @Excel(name = "标题")
    private String title;

    /** 交易对手名称 */
    @Excel(name = "交易对手")
    private String counterpartyName;

    /** 总金额 */
    @Excel(name = "总金额")
    private BigDecimal totalAmount;

    /** 币种 */
    @Excel(name = "币种")
    private String currency;

    /** 单据日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "单据日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date documentDate;

    /** 支付状态 */
    @Excel(name = "支付状态")
    private String paymentStatus;

    /** 收支方向 */
    @Excel(name = "收支方向")
    private String direction;

    /** 关联凭证ID */
    private Long credentialId;

    /** 来源类型 */
    private String sourceType;

    /** 来源系统 */
    private String sourceSystem;

    /** 外部ID */
    private String externalId;

    /** 附件路径 */
    private String attachmentPath;

    /** 状态 */
    private String status;

    /** 删除标志（0代表存在 2代表删除） */
    private String delFlag;

    /** 单据明细列表（非持久化字段） */
    private transient List<FinDocumentItem> items;

    public Long getDocumentId()
    {
        return documentId;
    }

    public void setDocumentId(Long documentId)
    {
        this.documentId = documentId;
    }

    public Long getProjectId()
    {
        return projectId;
    }

    public void setProjectId(Long projectId)
    {
        this.projectId = projectId;
    }

    public String getDocumentType()
    {
        return documentType;
    }

    public void setDocumentType(String documentType)
    {
        this.documentType = documentType;
    }

    public String getDocumentNumber()
    {
        return documentNumber;
    }

    public void setDocumentNumber(String documentNumber)
    {
        this.documentNumber = documentNumber;
    }

    public String getTitle()
    {
        return title;
    }

    public void setTitle(String title)
    {
        this.title = title;
    }

    public String getCounterpartyName()
    {
        return counterpartyName;
    }

    public void setCounterpartyName(String counterpartyName)
    {
        this.counterpartyName = counterpartyName;
    }

    public BigDecimal getTotalAmount()
    {
        return totalAmount;
    }

    public void setTotalAmount(BigDecimal totalAmount)
    {
        this.totalAmount = totalAmount;
    }

    public String getCurrency()
    {
        return currency;
    }

    public void setCurrency(String currency)
    {
        this.currency = currency;
    }

    public Date getDocumentDate()
    {
        return documentDate;
    }

    public void setDocumentDate(Date documentDate)
    {
        this.documentDate = documentDate;
    }

    public String getPaymentStatus()
    {
        return paymentStatus;
    }

    public void setPaymentStatus(String paymentStatus)
    {
        this.paymentStatus = paymentStatus;
    }

    public String getDirection()
    {
        return direction;
    }

    public void setDirection(String direction)
    {
        this.direction = direction;
    }

    public Long getCredentialId()
    {
        return credentialId;
    }

    public void setCredentialId(Long credentialId)
    {
        this.credentialId = credentialId;
    }

    public String getSourceType()
    {
        return sourceType;
    }

    public void setSourceType(String sourceType)
    {
        this.sourceType = sourceType;
    }

    public String getSourceSystem()
    {
        return sourceSystem;
    }

    public void setSourceSystem(String sourceSystem)
    {
        this.sourceSystem = sourceSystem;
    }

    public String getExternalId()
    {
        return externalId;
    }

    public void setExternalId(String externalId)
    {
        this.externalId = externalId;
    }

    public String getAttachmentPath()
    {
        return attachmentPath;
    }

    public void setAttachmentPath(String attachmentPath)
    {
        this.attachmentPath = attachmentPath;
    }

    public String getStatus()
    {
        return status;
    }

    public void setStatus(String status)
    {
        this.status = status;
    }

    public String getDelFlag()
    {
        return delFlag;
    }

    public void setDelFlag(String delFlag)
    {
        this.delFlag = delFlag;
    }

    public List<FinDocumentItem> getItems()
    {
        return items;
    }

    public void setItems(List<FinDocumentItem> items)
    {
        this.items = items;
    }
}
