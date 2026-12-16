# Add IR/ subdirectory to TableGen include path so .td files can find siblings
set(LLVM_TABLEGEN_FLAGS "-I${CMAKE_CURRENT_SOURCE_DIR}/IR")

set(tblgen_feat_list)
if(LLVM_MAJOR_VERSION_24_COMPATIBLE)
  list(APPEND tblgen_feat_list -D__LLVM_MAJOR_VERSION_24_COMPATIBLE__)
endif()

# TableGen for interfaces (must come before ops since ops depend on interfaces)
set(LLVM_TARGET_DEFINITIONS IR/AscendModelInterfaces.td)
mlir_tablegen(AscendModel/IR/AscendModelInterfaces.h.inc -gen-op-interface-decls)
mlir_tablegen(AscendModel/IR/AscendModelInterfaces.cpp.inc -gen-op-interface-defs)
add_public_tablegen_target(AscendModelInterfacesIncGen)

# TableGen for dialect and ops
set(LLVM_TARGET_DEFINITIONS IR/AscendModelOps.td)
mlir_tablegen(AscendModel/IR/AscendModelOps.h.inc -gen-op-decls ${tblgen_feat_list})
mlir_tablegen(AscendModel/IR/AscendModelOps.cpp.inc -gen-op-defs ${tblgen_feat_list})
mlir_tablegen(AscendModel/IR/AscendModelOpsEnums.h.inc -gen-enum-decls)
mlir_tablegen(AscendModel/IR/AscendModelOpsEnums.cpp.inc -gen-enum-defs)
mlir_tablegen(AscendModel/IR/AscendModelDialect.h.inc -gen-dialect-decls ${tblgen_feat_list})
mlir_tablegen(AscendModel/IR/AscendModelDialect.cpp.inc -gen-dialect-defs ${tblgen_feat_list})
mlir_tablegen(AscendModel/IR/AscendModelOpsAttrDefs.h.inc -gen-attrdef-decls)
mlir_tablegen(AscendModel/IR/AscendModelOpsAttrDefs.cpp.inc -gen-attrdef-defs)
mlir_tablegen(AscendModel/IR/AscendModelOpsTypes.h.inc -gen-typedef-decls)
mlir_tablegen(AscendModel/IR/AscendModelOpsTypes.cpp.inc -gen-typedef-defs)
add_public_tablegen_target(AscendModelOpsIncGen)
add_dependencies(AscendModelOpsIncGen AscendModelInterfacesIncGen)

# TableGen for passes
set(LLVM_TARGET_DEFINITIONS Transforms/Passes.td)
mlir_tablegen(AscendModel/Transforms/Passes.h.inc -gen-pass-decls -name AscendModel)
add_public_tablegen_target(AscendModelTransformsPassIncGen)

# Reset flags
set(LLVM_TABLEGEN_FLAGS "")
