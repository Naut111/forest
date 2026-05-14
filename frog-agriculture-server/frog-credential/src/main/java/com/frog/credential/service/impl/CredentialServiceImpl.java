package com.frog.credential.service.impl;

import java.util.List;
import com.frog.common.annotation.TenantScope;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.credential.mapper.CredentialMapper;
import com.frog.credential.domain.Credential;
import com.frog.credential.service.ICredentialService;

/**
 * 凭证Service业务层处理
 *
 * @author frog
 * @date 2024-01-01
 */
@Service
public class CredentialServiceImpl implements ICredentialService
{
    @Autowired
    private CredentialMapper credentialMapper;

    /**
     * 查询凭证列表
     *
     * @param credential 凭证
     * @return 凭证
     */
    @TenantScope
    @Override
    public List<Credential> selectCredentialList(Credential credential)
    {
        return credentialMapper.selectCredentialList(credential);
    }

    /**
     * 查询凭证
     *
     * @param credentialId 凭证主键
     * @return 凭证
     */
    @Override
    public Credential selectCredentialById(Long credentialId)
    {
        return credentialMapper.selectCredentialById(credentialId);
    }

    /**
     * 新增凭证
     *
     * @param credential 凭证
     * @return 结果
     */
    @Override
    public int insertCredential(Credential credential)
    {
        credential.setCreateBy(SecurityUtils.getUserId().toString());
        credential.setCreateTime(DateUtils.getNowDate());
        return credentialMapper.insertCredential(credential);
    }

    /**
     * 修改凭证
     *
     * @param credential 凭证
     * @return 结果
     */
    @Override
    public int updateCredential(Credential credential)
    {
        credential.setUpdateBy(SecurityUtils.getUserId().toString());
        credential.setUpdateTime(DateUtils.getNowDate());
        return credentialMapper.updateCredential(credential);
    }

    /**
     * 批量删除凭证
     *
     * @param credentialIds 需要删除的凭证主键
     * @return 结果
     */
    @Override
    public int deleteCredentialByIds(Long[] credentialIds)
    {
        return credentialMapper.deleteCredentialByIds(credentialIds);
    }

    /**
     * 根据业务实体查询凭证
     *
     * @param entityType 实体类型
     * @param entityId 实体ID
     * @return 凭证集合
     */
    @Override
    public List<Credential> selectCredentialsByEntity(String entityType, Long entityId)
    {
        return credentialMapper.selectCredentialsByEntity(entityType, entityId);
    }
}
