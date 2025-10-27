from core1 import Deployer  # 替换成实际模块路径

if __name__ == "__main__":
    deployer = Deployer(
        projectname="middleware",
        modelname="C66-test-allan",
        deploymodel="rolling",
        modeltype="backend"
        #version="z12345"
    )
        #version="v1.0.0"
        #deployer.create_nacos()
        #deployer.init_uat_prod()
        #deployer.deploy_fat_backend()
        #deployer.deploy_fat_frontend()
        #app_id = deployer.get_application_id()
        #print("✅ 应用 ID:", app_id)
    deployer.deploy_fat()


'''
        instance_ids=deployer.get_instance_ids()
        print(f"instance_ids{instance_ids}")

        projectid = deployer.get_projectid()
        print(f"projectid{projectid}")

        deployer.create_dns()
        deployer.create_nacos()
        deployer.create_setdns()
        deployer.fat_init()

        deployer.create_setroute()
        deployer.create_setsvc()
        deployer.create_component()
        comp_id = deployer.get_component_id()
        print("✅ 组件 ID:", comp_id)
        deployer.bind_base_swimlane()

        deployer.release_plans()
        deployer.update_component()
        #deployer.send_lark_notification()
        groupid = deployer.get_groupid()
        print(f"groupid{groupid}")
        deployer.createpipeline()
        deployer.init_service()
        deployer.swich_group()
'''


