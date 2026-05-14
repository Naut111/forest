package com.frog.credential.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 凭证对象 credential_credential
 *
 * @author frog
 * @date 2024-01-01
 */
public class Credential extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 凭证ID */
    private Long credentialId;

    /** 项目ID */
    @Excel(name = "项目ID")
    private Long projectId;

    /** 凭证类型 */
    @Excel(name = "凭证类型")
    private String credentialType;

    /** 凭证子类型 */
    @Excel(name = "凭证子类型")
    private String credentialSubtype;

    /** 标题 */
    @Excel(name = "标题")
    private String title;

    /** 描述 */
    @Excel(name = "描述")
    private String description;

    /** 关联实体类型 */
    @Excel(name = "关联实体类型")
    private String relatedEntityType;

    /** 关联实体ID */
    @Excel(name = "关联实体ID")
    private Long relatedEntityId;

    /** 凭证日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "凭证日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date credentialDate;

    /** 金额 */
    @Excel(name = "金额")
    private BigDecimal amount;

    /** 交易对手 */
    @Excel(name = "交易对手")
    private String counterparty;

    /** 数字哈希 */
    private String digitalHash;

    /** 前一哈希 */
    private String prevHash;

    /** 签署时间 */
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private Date signedAt;

    /** 验证状态 */
    @Excel(name = "验证状态")
    private String verificationStatus;

    /** 验证人 */
    private Long verifiedBy;

    /** 验证时间 */
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private Date verifiedAt;

    /** 状态 */
    private String status;

    /** 删除标志（0代表存在 2代表删除） */
    private String delFlag;

    public Long getCredentialId()
    {
        return credentialId;
    }

    public void setCredentialId(Long credentialId)
    {
        this.credentialId = credentialId;
    }

    public Long getProjectId()
    {
        return projectId;
    }

    public void setProjectId(Long projectId)
    {
        this.projectId = projectId;
    }

    public String getCredentialType()
    {
        return credentialType;
    }

    public void setCredentialType(String credentialType)
    {
        this.credentialType = credentialType;
    }

    public String getCredentialSubtype()
    {
        return credentialSubtype;
    }

    public void setCredentialSubtype(String credentialSubtype)
    {
        this.credentialSubtype = credentialSubtype;
    }

    public String getTitle()
    {
        return title;
    }

    public void setTitle(String title)
    {
        this.title = title;
    }

    public String getDescription()
    {
        return description;
    }

    public void setDescription(String description)
    {
        this.description = description;
    }

    public String getRelatedEntityType()
    {
        return relatedEntityType;
    }

    public void setRelatedEntityType(String relatedEntityType)
    {
        this.relatedEntityType = relatedEntityType;
    }

    public Long getRelatedEntityId()
    {
        return relatedEntityId;
    }

    public void setRelatedEntityId(Long relatedEntityId)
    {
        this.relatedEntityId = relatedEntityId;
    }

    public Date getCredentialDate()
    {
        return credentialDate;
    }

    public void setCredentialDate(Date credentialDate)
    {
        this.credentialDate = credentialDate;
    }

    public BigDecimal getAmount()
    {
        return amount;
    }

    public void setAmount(BigDecimal amount)
    {
        this.amount = amount;
    }

    public String getCounterparty()
    {
        return counterparty;
    }

    public void setCounterparty(String counterparty)
    {
        this.counterparty = counterparty;
    }

    public String getDigitalHash()
    {
        return digitalHash;
    }

    public void setDigitalHash(String digitalHash)
    {
        this.digitalHash = digitalHash;
    }

    public String getPrevHash()
    {
        return prevHash;
    }

    public void setPrevHash(String prevHash)
    {
        this.prevHash = prevHash;
    }

    public Date getSignedAt()
    {
        return signedAt;
    }

    public void setSignedAt(Date signedAt)
    {
        this.signedAt = signedAt;
    }

    public String getVerificationStatus()
    {
        return verificationStatus;
    }

    public void setVerificationStatus(String verificationStatus)
    {
        this.verificationStatus = verificationStatus;
    }

    public Long getVerifiedBy()
    {
        return verifiedBy;
    }

    public void setVerifiedBy(Long verifiedBy)
    {
        this.verifiedBy = verifiedBy;
    }

    public Date getVerifiedAt()
    {
        return verifiedAt;
    }

    public void setVerifiedAt(Date verifiedAt)
    {
        this.verifiedAt = verifiedAt;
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
}
