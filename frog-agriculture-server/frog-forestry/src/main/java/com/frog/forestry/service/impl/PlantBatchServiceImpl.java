package com.frog.forestry.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.forestry.mapper.PlantBatchMapper;
import com.frog.forestry.domain.PlantBatch;
import com.frog.forestry.service.IPlantBatchService;
import com.frog.common.annotation.TenantScope;

/**
 * 种植批次Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class PlantBatchServiceImpl implements IPlantBatchService
{
    @Autowired
    private PlantBatchMapper plantBatchMapper;

    @Override
    public PlantBatch selectPlantBatchByBatchId(Long batchId)
    {
        return plantBatchMapper.selectPlantBatchByBatchId(batchId);
    }

    @TenantScope
    @Override
    public List<PlantBatch> selectPlantBatchList(PlantBatch plantBatch)
    {
        return plantBatchMapper.selectPlantBatchList(plantBatch);
    }

    @Override
    public int insertPlantBatch(PlantBatch plantBatch)
    {
        plantBatch.setCreateBy(SecurityUtils.getUserId().toString());
        plantBatch.setCreateTime(DateUtils.getNowDate());
        return plantBatchMapper.insertPlantBatch(plantBatch);
    }

    @Override
    public int updatePlantBatch(PlantBatch plantBatch)
    {
        plantBatch.setUpdateBy(SecurityUtils.getUserId().toString());
        plantBatch.setUpdateTime(DateUtils.getNowDate());
        return plantBatchMapper.updatePlantBatch(plantBatch);
    }

    @Override
    public int deletePlantBatchByBatchIds(Long[] batchIds)
    {
        return plantBatchMapper.deletePlantBatchByBatchIds(batchIds);
    }

    @Override
    public int deletePlantBatchByBatchId(Long batchId)
    {
        return plantBatchMapper.deletePlantBatchByBatchId(batchId);
    }
}
