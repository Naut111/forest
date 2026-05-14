package com.frog.credential.controller;

import java.util.List;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;
import com.frog.common.annotation.Log;
import com.frog.common.core.controller.BaseController;
import com.frog.common.core.domain.AjaxResult;
import com.frog.common.enums.BusinessType;
import com.frog.common.utils.SecurityUtils;
import com.frog.common.utils.DateUtils;
import com.frog.common.core.page.TableDataInfo;
import com.frog.credential.domain.Credential;
import com.frog.credential.domain.CredentialFile;
import com.frog.credential.domain.CredentialChain;
import com.frog.credential.service.ICredentialService;
import com.frog.credential.service.ICredentialFileService;
import com.frog.credential.service.ICredentialChainService;
import com.frog.credential.util.CredentialHashUtil;

/**
 * 凭证管理Controller
 *
 * @author frog
 * @date 2024-01-01
 */
@RestController
@RequestMapping("/credential")
public class CredentialController extends BaseController
{
    @Autowired
    private ICredentialService credentialService;

    @Autowired
    private ICredentialFileService credentialFileService;

    @Autowired
    private ICredentialChainService credentialChainService;

    /**
     * 查询凭证列表
     */
    @PreAuthorize("@ss.hasPermi('credential:credential:list')")
    @GetMapping("/list")
    public TableDataInfo list(Credential credential)
    {
        startPage();
        List<Credential> list = credentialService.selectCredentialList(credential);
        return getDataTable(list);
    }

    /**
     * 获取凭证详细信息（含附件）
     */
    @PreAuthorize("@ss.hasPermi('credential:credential:query')")
    @GetMapping(value = "/{credentialId}")
    public AjaxResult getInfo(@PathVariable("credentialId") Long credentialId)
    {
        Credential credential = credentialService.selectCredentialById(credentialId);
        AjaxResult ajax = AjaxResult.success(credential);
        List<CredentialFile> files = credentialFileService.selectFilesByCredentialId(credentialId);
        ajax.put("files", files);
        return ajax;
    }

    /**
     * 新增凭证
     */
    @PreAuthorize("@ss.hasPermi('credential:credential:add')")
    @Log(title = "凭证管理", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody Credential credential)
    {
        // 设置企业ID
        credential.setCompanyId(SecurityUtils.getCompanyId());
        credential.setCreateBy(SecurityUtils.getUsername());
        credential.setCreateTime(DateUtils.getNowDate());

        // 计算凭证哈希 (使用统一的 buildHashContent)
        try {
            String content = CredentialHashUtil.buildHashContent(credential);
            String prevHash = credential.getPrevHash() != null ? credential.getPrevHash() : "";
            String hash = CredentialHashUtil.hashCredential(content, prevHash);
            credential.setDigitalHash(hash);
            credential.setSignedAt(DateUtils.getNowDate());
        } catch (Exception e) {
            logger.error("计算凭证哈希失败", e);
        }

        return toAjax(credentialService.insertCredential(credential));
    }

    /**
     * 修改凭证
     */
    @PreAuthorize("@ss.hasPermi('credential:credential:edit')")
    @Log(title = "凭证管理", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody Credential credential)
    {
        return toAjax(credentialService.updateCredential(credential));
    }

    /**
     * 删除凭证
     */
    @PreAuthorize("@ss.hasPermi('credential:credential:remove')")
    @Log(title = "凭证管理", businessType = BusinessType.DELETE)
    @DeleteMapping("/{credentialIds}")
    public AjaxResult remove(@PathVariable Long[] credentialIds)
    {
        return toAjax(credentialService.deleteCredentialByIds(credentialIds));
    }

    /**
     * 上传凭证附件
     */
    @PreAuthorize("@ss.hasPermi('credential:credential:add')")
    @Log(title = "凭证附件上传", businessType = BusinessType.INSERT)
    @PostMapping("/upload/{credentialId}")
    public AjaxResult upload(@PathVariable("credentialId") Long credentialId, MultipartFile file)
    {
        try
        {
            if (file == null || file.isEmpty())
            {
                return AjaxResult.error("上传文件不能为空");
            }
            // 计算文件哈希
            String fileHash = CredentialHashUtil.hashFile(file.getInputStream());

            CredentialFile credentialFile = new CredentialFile();
            credentialFile.setCredentialId(credentialId);
            credentialFile.setFileName(file.getOriginalFilename());
            credentialFile.setFileType(file.getContentType());
            credentialFile.setFileSize(file.getSize());
            credentialFile.setFileHash(fileHash);
            // 文件存储路径由实际文件上传服务决定，此处设为临时值
            credentialFile.setFilePath("/credential/files/" + credentialId + "/" + file.getOriginalFilename());
            credentialFile.setCompanyId(SecurityUtils.getCompanyId());

            credentialFileService.insertFile(credentialFile);
            AjaxResult ajax = AjaxResult.success();
            ajax.put("fileId", credentialFile.getFileId());
            ajax.put("fileHash", fileHash);
            return ajax;
        }
        catch (Exception e)
        {
            return AjaxResult.error("文件上传失败：" + e.getMessage());
        }
    }

    /**
     * 根据业务实体查询凭证
     */
    @PreAuthorize("@ss.hasPermi('credential:credential:list')")
    @GetMapping("/entity/{entityType}/{entityId}")
    public AjaxResult getByEntity(@PathVariable("entityType") String entityType,
                                  @PathVariable("entityId") Long entityId)
    {
        List<Credential> list = credentialService.selectCredentialsByEntity(entityType, entityId);
        return AjaxResult.success(list);
    }

    /**
     * 验证凭证哈希链完整性
     */
    @PreAuthorize("@ss.hasPermi('credential:credential:query')")
    @GetMapping("/verify/{credentialId}")
    public AjaxResult verify(@PathVariable("credentialId") Long credentialId)
    {
        try
        {
            Credential credential = credentialService.selectCredentialById(credentialId);
            if (credential == null)
            {
                return AjaxResult.error("凭证不存在");
            }
            String content = CredentialHashUtil.buildHashContent(credential);
            boolean valid = CredentialHashUtil.verifyChain(content, credential.getPrevHash(), credential.getDigitalHash());
            AjaxResult ajax = AjaxResult.success();
            ajax.put("valid", valid);
            ajax.put("digitalHash", credential.getDigitalHash());
            return ajax;
        }
        catch (Exception e)
        {
            return AjaxResult.error("验证失败：" + e.getMessage());
        }
    }

    /**
     * 查询项目凭证链
     */
    @PreAuthorize("@ss.hasPermi('credential:credential:list')")
    @GetMapping("/chain/{projectId}")
    public AjaxResult getChain(@PathVariable("projectId") Long projectId)
    {
        Long companyId = SecurityUtils.getCompanyId();
        List<CredentialChain> list = credentialChainService.selectChainByProject(companyId, projectId);
        return AjaxResult.success(list);
    }
}
