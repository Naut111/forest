package com.frog.livestock.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.livestock.mapper.BreedBatchMapper;
import com.frog.livestock.domain.BreedBatch;
import com.frog.livestock.service.IBreedBatchService;
import com.frog.common.annotation.TenantScope;

/**
 * 养殖批次Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class BreedBatchServiceImpl implements IBreedBatchService
{
    @Autowired
    private BreedBatchMapper breedBatchMapper;

    @Override
    public BreedBatch selectBreedBatchByBatchId(Long batchId)
    {
        return breedBatchMapper.selectBreedBatchByBatchId(batchId);
    }

    @TenantScope
    @Override
    public List<BreedBatch> selectBreedBatchList(BreedBatch breedBatch)
    {
        return breedBatchMapper.selectBreedBatchList(breedBatch);
    }

    @Override
    public int insertBreedBatch(BreedBatch breedBatch)
    {
        breedBatch.setCreateBy(SecurityUtils.getUserId().toString());
        breedBatch.setCreateTime(DateUtils.getNowDate());
        return breedBatchMapper.insertBreedBatch(breedBatch);
    }

    @Override
    public int updateBreedBatch(BreedBatch breedBatch)
    {
        breedBatch.setUpdateBy(SecurityUtils.getUserId().toString());
        breedBatch.setUpdateTime(DateUtils.getNowDate());
        return breedBatchMapper.updateBreedBatch(breedBatch);
    }

    @Override
    public int deleteBreedBatchByBatchIds(Long[] batchIds)
    {
        return breedBatchMapper.deleteBreedBatchByBatchIds(batchIds);
    }

    @Override
    public int deleteBreedBatchByBatchId(Long batchId)
    {
        return breedBatchMapper.deleteBreedBatchByBatchId(batchId);
    }
}
