package com.frog.credential.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.credential.mapper.CredentialFileMapper;
import com.frog.credential.domain.CredentialFile;
import com.frog.credential.service.ICredentialFileService;

/**
 * 凭证附件Service业务层处理
 *
 * @author frog
 * @date 2024-01-01
 */
@Service
public class CredentialFileServiceImpl implements ICredentialFileService
{
    @Autowired
    private CredentialFileMapper credentialFileMapper;

    /**
     * 根据凭证ID查询附件列表
     *
     * @param credentialId 凭证ID
     * @return 附件集合
     */
    @Override
    public List<CredentialFile> selectFilesByCredentialId(Long credentialId)
    {
        return credentialFileMapper.selectFilesByCredentialId(credentialId);
    }

    /**
     * 新增附件
     *
     * @param credentialFile 附件
     * @return 结果
     */
    @Override
    public int insertFile(CredentialFile credentialFile)
    {
        credentialFile.setCreateBy(SecurityUtils.getUserId().toString());
        credentialFile.setCreateTime(DateUtils.getNowDate());
        return credentialFileMapper.insertFile(credentialFile);
    }

    /**
     * 根据凭证ID删除附件
     *
     * @param credentialId 凭证ID
     * @return 结果
     */
    @Override
    public int deleteFilesByCredentialId(Long credentialId)
    {
        return credentialFileMapper.deleteFilesByCredentialId(credentialId);
    }
}
