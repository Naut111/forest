package com.frog.credential.domain;

import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 凭证链对象 credential_chain
 *
 * @author frog
 * @date 2024-01-01
 */
public class CredentialChain extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 链ID */
    private Long chainId;

    /** 项目ID */
    @Excel(name = "项目ID")
    private Long projectId;

    /** 链名称 */
    @Excel(name = "链名称")
    private String chainName;

    /** 链阶段 */
    @Excel(name = "链阶段")
    private String chainStage;

    /** 凭证ID */
    @Excel(name = "凭证ID")
    private Long credentialId;

    /** 前一凭证ID */
    @Excel(name = "前一凭证ID")
    private Long prevCredentialId;

    /** 序号 */
    @Excel(name = "序号")
    private Integer sequenceNum;

    public Long getChainId()
    {
        return chainId;
    }

    public void setChainId(Long chainId)
    {
        this.chainId = chainId;
    }

    public Long getProjectId()
    {
        return projectId;
    }

    public void setProjectId(Long projectId)
    {
        this.projectId = projectId;
    }

    public String getChainName()
    {
        return chainName;
    }

    public void setChainName(String chainName)
    {
        this.chainName = chainName;
    }

    public String getChainStage()
    {
        return chainStage;
    }

    public void setChainStage(String chainStage)
    {
        this.chainStage = chainStage;
    }

    public Long getCredentialId()
    {
        return credentialId;
    }

    public void setCredentialId(Long credentialId)
    {
        this.credentialId = credentialId;
    }

    public Long getPrevCredentialId()
    {
        return prevCredentialId;
    }

    public void setPrevCredentialId(Long prevCredentialId)
    {
        this.prevCredentialId = prevCredentialId;
    }

    public Integer getSequenceNum()
    {
        return sequenceNum;
    }

    public void setSequenceNum(Integer sequenceNum)
    {
        this.sequenceNum = sequenceNum;
    }
}
