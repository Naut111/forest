package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestSitePreparation;

public interface IForestSitePreparationService 
{
    public ForestSitePreparation selectForestSitePreparationById(Long preparationId);
    public ForestSitePreparation selectForestSitePreparationByLandId(Long landId);
    public List<ForestSitePreparation> selectForestSitePreparationList(ForestSitePreparation forestSitePreparation);
    public int insertForestSitePreparation(ForestSitePreparation forestSitePreparation);
    public int updateForestSitePreparation(ForestSitePreparation forestSitePreparation);
    public int deleteForestSitePreparationByIds(Long[] preparationIds);
    public int deleteForestSitePreparationById(Long preparationId);
}