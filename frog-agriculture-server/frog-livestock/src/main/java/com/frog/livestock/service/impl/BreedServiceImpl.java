package com.frog.livestock.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.livestock.mapper.BreedMapper;
import com.frog.livestock.domain.Breed;
import com.frog.livestock.service.IBreedService;
import com.frog.common.annotation.TenantScope;

/**
 * 品种Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class BreedServiceImpl implements IBreedService
{
    @Autowired
    private BreedMapper breedMapper;

    @Override
    public Breed selectBreedByBreedId(Long breedId)
    {
        return breedMapper.selectBreedByBreedId(breedId);
    }

    @TenantScope
    @Override
    public List<Breed> selectBreedList(Breed breed)
    {
        return breedMapper.selectBreedList(breed);
    }

    @Override
    public int insertBreed(Breed breed)
    {
        breed.setCreateBy(SecurityUtils.getUserId().toString());
        breed.setCreateTime(DateUtils.getNowDate());
        return breedMapper.insertBreed(breed);
    }

    @Override
    public int updateBreed(Breed breed)
    {
        breed.setUpdateBy(SecurityUtils.getUserId().toString());
        breed.setUpdateTime(DateUtils.getNowDate());
        return breedMapper.updateBreed(breed);
    }

    @Override
    public int deleteBreedByBreedIds(Long[] breedIds)
    {
        return breedMapper.deleteBreedByBreedIds(breedIds);
    }

    @Override
    public int deleteBreedByBreedId(Long breedId)
    {
        return breedMapper.deleteBreedByBreedId(breedId);
    }
}
