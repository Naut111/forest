package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.agriculture.domain.LandAttachment;
import com.frog.agriculture.mapper.LandAttachmentMapper;
import com.frog.agriculture.service.ILandAttachmentService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;

/**
 * 地块附件 Service 业务层处理
 * 
 * @author nealtsiao
 * @date 2026-04-21
 */
@Service
public class LandAttachmentServiceImpl implements ILandAttachmentService 
{
    @Autowired
    private LandAttachmentMapper landAttachmentMapper;

    /**
     * 查询地块附件
     * 
     * @param attachmentId 地块附件 ID
     * @return 地块附件
     */
    @Override
    public LandAttachment selectLandAttachmentById(Long attachmentId)
    {
        return landAttachmentMapper.selectLandAttachmentById(attachmentId);
    }

    /**
     * 查询地块附件列表
     * 
     * @param landAttachment 地块附件
     * @return 地块附件
     */
    @Override
    public List<LandAttachment> selectLandAttachmentList(LandAttachment landAttachment)
    {
        return landAttachmentMapper.selectLandAttachmentList(landAttachment);
    }

    /**
     * 根据地块 ID 查询附件列表
     * 
     * @param landId 地块 ID
     * @return 附件列表
     */
    @Override
    public List<LandAttachment> selectLandAttachmentsByLandId(Long landId)
    {
        return landAttachmentMapper.selectLandAttachmentsByLandId(landId);
    }

    /**
     * 新增地块附件
     * 
     * @param landAttachment 地块附件
     * @return 结果
     */
    @Override
    public int insertLandAttachment(LandAttachment landAttachment)
    {
        landAttachment.setUploadTime(DateUtils.getNowDate());
        landAttachment.setUploadBy(SecurityUtils.getUsername());
        return landAttachmentMapper.insertLandAttachment(landAttachment);
    }

    /**
     * 修改地块附件
     * 
     * @param landAttachment 地块附件
     * @return 结果
     */
    @Override
    public int updateLandAttachment(LandAttachment landAttachment)
    {
        return landAttachmentMapper.updateLandAttachment(landAttachment);
    }

    /**
     * 批量删除地块附件
     * 
     * @param attachmentIds 需要删除的地块附件 ID
     * @return 结果
     */
    @Override
    public int deleteLandAttachmentByIds(Long[] attachmentIds)
    {
        return landAttachmentMapper.deleteLandAttachmentByIds(attachmentIds);
    }

    /**
     * 删除地块附件信息
     * 
     * @param attachmentId 地块附件 ID
     * @return 结果
     */
    @Override
    public int deleteLandAttachmentById(Long attachmentId)
    {
        return landAttachmentMapper.deleteLandAttachmentById(attachmentId);
    }
}
