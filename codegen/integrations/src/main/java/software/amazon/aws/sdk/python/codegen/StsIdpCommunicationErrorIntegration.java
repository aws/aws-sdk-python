/*
 * Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
 * SPDX-License-Identifier: Apache-2.0
 */
package software.amazon.aws.sdk.python.codegen;

import java.util.List;
import software.amazon.smithy.aws.traits.ServiceTrait;
import software.amazon.smithy.codegen.core.Symbol;
import software.amazon.smithy.codegen.core.SymbolReference;
import software.amazon.smithy.model.shapes.ServiceShape;
import software.amazon.smithy.python.codegen.CodegenUtils;
import software.amazon.smithy.python.codegen.GenerationContext;
import software.amazon.smithy.python.codegen.PythonDependency;
import software.amazon.smithy.python.codegen.SmithyPythonDependency;
import software.amazon.smithy.python.codegen.SyncVariant;
import software.amazon.smithy.python.codegen.integrations.PythonIntegration;
import software.amazon.smithy.python.codegen.integrations.RuntimeClientPlugin;

/**
 * Retries STS's {@code IDPCommunicationError} as a transient error, which the generic retry rules don't.
 */
public final class StsIdpCommunicationErrorIntegration implements PythonIntegration {

    private static final String FILE = "retries";

    // The protocol sets the error code when it builds the error, before this hook runs.
    private static final String INTERCEPTOR_MODULE = """
            class IDPCommunicationErrorInterceptor($1T[Any, Any, Any, Any]):
                \"\"\"Marks IDPCommunicationError as safe to retry.\"\"\"

                def modify_before_attempt_completion(
                    self, context: $2T[Any, Any, Any, Any | None]
                ) -> Any | Exception:
                    error = context.response
                    if (
                        isinstance(error, $3T)
                        and error.response_metadata.error_code == "IDPCommunicationError"
                    ):
                        error.is_retry_safe = True
                    return error
            """;

    private static final String PLUGIN_MODULE = """
            def sts_retry_plugin(config: $1T) -> None:
                config.interceptors.append($2T())
            """;

    private static final Symbol INTERCEPTOR_BASE = runtimeSymbol(
            "smithy_core.interceptors", "Interceptor", SmithyPythonDependency.SMITHY_CORE);
    private static final Symbol OUTPUT_CONTEXT = runtimeSymbol(
            "smithy_core.interceptors", "OutputContext", SmithyPythonDependency.SMITHY_CORE);
    private static final Symbol CALL_ERROR = runtimeSymbol(
            "smithy_core.exceptions", "CallError", SmithyPythonDependency.SMITHY_CORE);

    @Override
    public List<RuntimeClientPlugin> getClientPlugins(GenerationContext context) {
        var moduleName = context.settings().moduleName();
        var interceptor = Symbol.builder()
                .name("IDPCommunicationErrorInterceptor")
                .namespace(moduleName + "._private." + FILE, ".")
                .definitionFile("./src/" + moduleName + "/_private/" + FILE + ".py")
                .build();
        var plugin = SymbolReference.builder()
                .symbol(CodegenUtils.aioSymbol(context.settings(), FILE, "sts_retry_plugin"))
                .build();

        return List.of(RuntimeClientPlugin.builder()
                .servicePredicate((model, service) -> isSts(service))
                .pythonPlugin(plugin)
                .writeAdditionalFiles(c -> {
                    c.writerDelegator()
                            .useFileWriter(interceptor.getDefinitionFile(), interceptor.getNamespace(), writer -> {
                                writer.addStdlibImport("typing", "Any");
                                writer.write(INTERCEPTOR_MODULE, INTERCEPTOR_BASE, OUTPUT_CONTEXT, CALL_ERROR);
                            });
                    var pluginFile = plugin.getSymbol().getDefinitionFile();
                    var asyncConfig = CodegenUtils.getAsyncConfigSymbol(c.settings(), c.model());
                    c.writerDelegator()
                            .useFileWriter(pluginFile, plugin.getSymbol().getNamespace(), writer -> {
                                writer.write(PLUGIN_MODULE, asyncConfig, interceptor);
                            });
                    return List.of(
                            interceptor.getDefinitionFile(),
                            pluginFile,
                            SyncVariant.writeSyncTwin(c, plugin.getSymbol(), PLUGIN_MODULE, asyncConfig, interceptor));
                })
                .build());
    }

    private static boolean isSts(ServiceShape service) {
        return service.getTrait(ServiceTrait.class)
                .map(trait -> trait.getSdkId().equals("STS"))
                .orElse(false);
    }

    private static Symbol runtimeSymbol(String namespace, String name, PythonDependency dependency) {
        return Symbol.builder()
                .namespace(namespace, ".")
                .name(name)
                .addDependency(dependency)
                .build();
    }
}
