package com.frog.web.controller.system;

import java.util.List;
import java.util.Set;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;
import com.frog.common.constant.Constants;
import com.frog.common.core.domain.AjaxResult;
import com.frog.common.core.domain.entity.SysMenu;
import com.frog.common.core.domain.entity.SysUser;
import com.frog.common.core.domain.model.LoginBody;
import com.frog.common.core.domain.model.LoginUser;
import com.frog.common.utils.SecurityUtils;
import com.frog.framework.web.service.SysLoginService;
import com.frog.framework.web.service.SysPermissionService;
import com.frog.system.domain.SysCompany;
import com.frog.system.domain.SysProject;
import com.frog.system.service.ISysCompanyService;
import com.frog.system.service.ISysMenuService;
import com.frog.system.service.ISysProjectService;

/**
 * 登录验证
 * 
 * @author ruoyi
 */
@RestController
public class SysLoginController
{
    @Autowired
    private SysLoginService loginService;

    @Autowired
    private ISysMenuService menuService;

    @Autowired
    private SysPermissionService permissionService;

    @Autowired
    private ISysCompanyService companyService;

    @Autowired(required = false)
    private ISysProjectService projectService;

    /**
     * 登录方法
     * 
     * @param loginBody 登录信息
     * @return 结果
     */
    @PostMapping("/login")
    public AjaxResult login(@RequestBody LoginBody loginBody)
    {
        AjaxResult ajax = AjaxResult.success();
        // 生成令牌
        String token = loginService.login(loginBody.getUsername(), loginBody.getPassword(), loginBody.getCode(),
                loginBody.getUuid());
        ajax.put(Constants.TOKEN, token);
        return ajax;
    }

    /**
     * 获取用户信息
     * 
     * @return 用户信息
     */
    @GetMapping("getInfo")
    public AjaxResult getInfo()
    {
        LoginUser loginUser = SecurityUtils.getLoginUser();
        SysUser user = loginUser.getUser();
        // 角色集合
        Set<String> roles = permissionService.getRolePermission(user);
        // 权限集合
        Set<String> permissions = permissionService.getMenuPermission(user);
        AjaxResult ajax = AjaxResult.success();
        ajax.put("user", user);
        ajax.put("roles", roles);
        ajax.put("permissions", permissions);

        // 加载完整企业信息
        Long companyId = loginUser.getCompanyId();
        if (companyId != null && companyId > 0)
        {
            SysCompany company = companyService.selectCompanyById(companyId);
            if (company != null)
            {
                ajax.put("companyId", company.getCompanyId());
                ajax.put("companyName", company.getCompanyName());
                ajax.put("industryType", company.getIndustryType());
            }
            // 加载该企业下的项目列表
            if (projectService != null)
            {
                SysProject query = new SysProject();
                query.setCompanyId(companyId);
                List<SysProject> projects = projectService.selectProjectList(query);
                ajax.put("projects", projects);
            }
        }
        else
        {
            // 平台管理员
            ajax.put("companyId", 0L);
            ajax.put("companyName", "格汭灵境（平台运营方）");
            ajax.put("industryType", "");
        }
        return ajax;
    }

    /**
     * 获取路由信息
     * 
     * @return 路由信息
     */
    @GetMapping("getRouters")
    public AjaxResult getRouters()
    {
        Long userId = SecurityUtils.getUserId();
        List<SysMenu> menus = menuService.selectMenuTreeByUserId(userId);
        return AjaxResult.success(menuService.buildMenus(menus));
    }
}
