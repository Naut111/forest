package com.frog.livestock.mapper;

import java.util.List;
import com.frog.livestock.domain.Breed;

/**
 * 品种Mapper接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface BreedMapper
{
    public Breed selectBreedByBreedId(Long breedId);

    public List<Breed> selectBreedList(Breed breed);

    public int insertBreed(Breed breed);

    public int updateBreed(Breed breed);

    public int deleteBreedByBreedId(Long breedId);

    public int deleteBreedByBreedIds(Long[] breedIds);
}
