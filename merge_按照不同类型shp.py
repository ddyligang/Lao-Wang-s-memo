import arcpy
import os

def safe_merge_by_type(input_folder, output_folder):
    """按类型安全合并Shapefile（含多重验证）"""
    try:
        arcpy.env.overwriteOutput = True
        shp_by_type = {}  # 按类型存储Shapefile路径
        error_log = []

        # 递归搜索文件
        for root, _, files in os.walk(input_folder):
            for f in files:
                if f.lower().endswith(".shp"):
                    full_path = os.path.join(root, f)
                    
                    # 多重验证
                    validation = {
                        "文件存在": os.path.exists(full_path),
                        "ArcGIS可访问": arcpy.Exists(full_path),
                        "非空文件": os.path.getsize(full_path) > 0,
                        "组件完整": all([
                            os.path.exists(full_path.replace('.shp', ext))
                            for ext in ['.shx', '.dbf']
                        ])
                    }
                    
                    if all(validation.values()):
                        # 获取几何类型
                        desc = arcpy.Describe(full_path)
                        shape_type = desc.shapeType
                        
                        # 按类型分组
                        if shape_type not in shp_by_type:
                            shp_by_type[shape_type] = []
                        shp_by_type[shape_type].append(full_path)
                    else:
                        error_log.append((full_path, validation))

        # 输出验证结果
        arcpy.AddMessage("\n验证结果：")
        for path, checks in error_log:
            arcpy.AddWarning(f"无效文件：{path}")
            for check_name, status in checks.items():
                arcpy.AddMessage(f"  {check_name}: {'通过' if status else '失败'}")

        # 按类型执行合并
        for shape_type, shp_list in shp_by_type.items():
            if shp_list:
                # 创建输出文件名
                output_fc = os.path.join(output_folder, f"Merged_{shape_type}.shp")
                
                # 执行合并
                arcpy.management.Merge(shp_list, output_fc)
                arcpy.AddMessage(f"成功合并 {len(shp_list)} 个{shape_type}类型文件到: {output_fc}")

        if not shp_by_type:
            arcpy.AddError("无有效文件可合并")

    except Exception as e:
        arcpy.AddError(f"错误: {str(e)}")

# 使用示例
if __name__ == "__main__":
    input_folder = r"D:\汇总"
    output_folder = r"D:\汇总" 
    safe_merge_by_type(input_folder, output_folder)