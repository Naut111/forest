package com.frog.credential.service.impl;

import java.util.List;
import com.frog.common.annotation.TenantScope;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.credential.mapper.CredentialChainMapper;
import com.frog.credential.domain.CredentialChain;
import com.frog.credential.service.ICredentialChainService;

/**
 * 凭证链Service业务层处理
 *
 * @author frog
 * @date 2024-01-01
 */
@Service
public class CredentialChainServiceImpl implements ICredentialChainService
{
    @Autowired
    private CredentialChainMapper credentialChainMapper;

    /**
     * 根据项目查询凭证链
     *
     * @param companyId 企业ID
     * @param projectId 项目ID
     * @return 凭证链集合
     */
    @TenantScope
    @Override
    public List<CredentialChain> selectChainByProject(Long companyId, Long projectId)
    {
        return credentialChainMapper.selectChainByProject(companyId, projectId);
    }

    /**
     * 新增凭证链节点
     *
     * @param credentialChain 凭证链节点
     * @return 结果
     */
    @Override
    public int insertChainNode(CredentialChain credentialChain)
    {
        credentialChain.setCreateBy(SecurityUtils.getUserId().toString());
        credentialChain.setCreateTime(DateUtils.getNowDate());
        return credentialChainMapper.insertChainNode(credentialChain);
    }

    /**
     * 查询链中最新节点
     *
     * @param companyId 企业ID
     * @param projectId 项目ID
     * @return 最新凭证链节点
     */
    @Override
    public CredentialChain selectLatestInChain(Long companyId, Long projectId)
    {
        return credentialChainMapper.selectLatestInChain(companyId, projectId);
    }
}
