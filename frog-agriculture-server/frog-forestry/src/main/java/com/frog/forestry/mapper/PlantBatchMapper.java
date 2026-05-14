package com.frog.forestry.mapper;

import java.util.List;
import com.frog.forestry.domain.PlantBatch;

/**
 * 种植批次Mapper接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface PlantBatchMapper
{
    public PlantBatch selectPlantBatchByBatchId(Long batchId);

    public List<PlantBatch> selectPlantBatchList(PlantBatch plantBatch);

    public int insertPlantBatch(PlantBatch plantBatch);

    public int updatePlantBatch(PlantBatch plantBatch);

    public int deletePlantBatchByBatchId(Long batchId);

    public int deletePlantBatchByBatchIds(Long[] batchIds);
}
