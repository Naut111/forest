package com.frog.livestock.mapper;

import java.util.List;
import com.frog.livestock.domain.BreedBatch;

/**
 * 养殖批次Mapper接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface BreedBatchMapper
{
    public BreedBatch selectBreedBatchByBatchId(Long batchId);

    public List<BreedBatch> selectBreedBatchList(BreedBatch breedBatch);

    public int insertBreedBatch(BreedBatch breedBatch);

    public int updateBreedBatch(BreedBatch breedBatch);

    public int deleteBreedBatchByBatchId(Long batchId);

    public int deleteBreedBatchByBatchIds(Long[] batchIds);
}
