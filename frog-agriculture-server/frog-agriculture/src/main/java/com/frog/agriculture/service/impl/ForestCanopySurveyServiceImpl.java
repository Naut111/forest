package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestCanopySurveyMapper;
import com.frog.agriculture.domain.ForestCanopySurvey;
import com.frog.agriculture.service.IForestCanopySurveyService;

@Service
public class ForestCanopySurveyServiceImpl implements IForestCanopySurveyService 
{
    @Autowired
    private ForestCanopySurveyMapper forestCanopySurveyMapper;

    @Override
    public ForestCanopySurvey selectForestCanopySurveyById(Long surveyId)
    {
        return forestCanopySurveyMapper.selectForestCanopySurveyById(surveyId);
    }

    @Override
    public ForestCanopySurvey selectForestCanopySurveyByLandId(Long landId)
    {
        return forestCanopySurveyMapper.selectForestCanopySurveyByLandId(landId);
    }

    @Override
    public List<ForestCanopySurvey> selectForestCanopySurveyList(ForestCanopySurvey forestCanopySurvey)
    {
        return forestCanopySurveyMapper.selectForestCanopySurveyList(forestCanopySurvey);
    }

    @Override
    public int insertForestCanopySurvey(ForestCanopySurvey forestCanopySurvey)
    {
        forestCanopySurvey.setCreateTime(DateUtils.getNowDate());
        return forestCanopySurveyMapper.insertForestCanopySurvey(forestCanopySurvey);
    }

    @Override
    public int updateForestCanopySurvey(ForestCanopySurvey forestCanopySurvey)
    {
        forestCanopySurvey.setUpdateTime(DateUtils.getNowDate());
        return forestCanopySurveyMapper.updateForestCanopySurvey(forestCanopySurvey);
    }

    @Override
    public int deleteForestCanopySurveyByIds(Long[] surveyIds)
    {
        return forestCanopySurveyMapper.deleteForestCanopySurveyByIds(surveyIds);
    }

    @Override
    public int deleteForestCanopySurveyById(Long surveyId)
    {
        return forestCanopySurveyMapper.deleteForestCanopySurveyById(surveyId);
    }
}