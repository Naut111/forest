package com.frog.livestock.service;

import java.util.List;
import com.frog.livestock.domain.BreedBatch;

/**
 * 养殖批次Service接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface IBreedBatchService
{
    public BreedBatch selectBreedBatchByBatchId(Long batchId);

    public List<BreedBatch> selectBreedBatchList(BreedBatch breedBatch);

    public int insertBreedBatch(BreedBatch breedBatch);

    public int updateBreedBatch(BreedBatch breedBatch);

    public int deleteBreedBatchByBatchIds(Long[] batchIds);

    public int deleteBreedBatchByBatchId(Long batchId);
}
