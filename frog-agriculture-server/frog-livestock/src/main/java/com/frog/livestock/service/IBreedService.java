package com.frog.livestock.service;

import java.util.List;
import com.frog.livestock.domain.Breed;

/**
 * 品种Service接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface IBreedService
{
    public Breed selectBreedByBreedId(Long breedId);

    public List<Breed> selectBreedList(Breed breed);

    public int insertBreed(Breed breed);

    public int updateBreed(Breed breed);

    public int deleteBreedByBreedIds(Long[] breedIds);

    public int deleteBreedByBreedId(Long breedId);
}
