package com.frog.credential.service;

import java.util.List;
import com.frog.credential.domain.CredentialFile;

/**
 * 凭证附件Service接口
 *
 * @author frog
 * @date 2024-01-01
 */
public interface ICredentialFileService
{
    /**
     * 根据凭证ID查询附件列表
     *
     * @param credentialId 凭证ID
     * @return 附件集合
     */
    public List<CredentialFile> selectFilesByCredentialId(Long credentialId);

    /**
     * 新增附件
     *
     * @param credentialFile 附件
     * @return 结果
     */
    public int insertFile(CredentialFile credentialFile);

    /**
     * 根据凭证ID删除附件
     *
     * @param credentialId 凭证ID
     * @return 结果
     */
    public int deleteFilesByCredentialId(Long credentialId);
}
