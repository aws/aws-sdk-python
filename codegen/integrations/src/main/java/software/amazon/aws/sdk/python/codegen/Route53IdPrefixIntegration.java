/*
 * Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
 * SPDX-License-Identifier: Apache-2.0
 */
package software.amazon.aws.sdk.python.codegen;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import software.amazon.smithy.aws.traits.ServiceTrait;
import software.amazon.smithy.codegen.core.Symbol;
import software.amazon.smithy.codegen.core.SymbolReference;
import software.amazon.smithy.model.Model;
import software.amazon.smithy.model.knowledge.TopDownIndex;
import software.amazon.smithy.model.shapes.ServiceShape;
import software.amazon.smithy.model.shapes.ShapeId;
import software.amazon.smithy.python.codegen.CodegenUtils;
import software.amazon.smithy.python.codegen.GenerationContext;
import software.amazon.smithy.python.codegen.PythonDependency;
import software.amazon.smithy.python.codegen.SmithyPythonDependency;
import software.amazon.smithy.python.codegen.SyncVariant;
import software.amazon.smithy.python.codegen.integrations.PythonIntegration;
import software.amazon.smithy.python.codegen.integrations.RuntimeClientPlugin;
import software.amazon.smithy.python.codegen.writer.PythonWriter;

/**
 * Strips the resource-type prefix from Route 53 IDs in requests, as botocore's
 * {@code fix_route53_ids} does.
 *
 * <p>Route 53 returns IDs such as {@code /hostedzone/Z123} and {@code /change/C123}, but its
 * operations take only the last part. Without this, passing an ID from one response to the
 * next request sends {@code /hostedzone/%2Fhostedzone%2FZ123} and fails.
 */
public final class Route53IdPrefixIntegration implements PythonIntegration {

    private static final String FILE = "ids";

    // The shapes botocore strips. No member targets DelegationSetId today, since delegation set IDs
    // target ResourceId, but it stays in case the model adds one. Like every other SDK, this
    // leaves TagResourceId alone.
    static final Set<ShapeId> ID_SHAPES = Set.of(
            ShapeId.from("com.amazonaws.route53#ResourceId"),
            ShapeId.from("com.amazonaws.route53#DelegationSetId"),
            ShapeId.from("com.amazonaws.route53#ChangeId"));

    private static final String INTERCEPTOR_MODULE = """
            # The input members, by operation, that take a Route 53 ID.
            _ID_MEMBERS: dict[str, tuple[str, ...]] = {
            ${4C|}
            }


            class StripIdPrefixInterceptor($1T[Any, Any, Any, Any]):
                \"\"\"Strips the resource-type prefix from Route 53 IDs.

                Route 53 returns IDs such as ``/hostedzone/Z123``, but takes only ``Z123``, so
                an ID from one response can be passed as is to the next request.
                \"\"\"

                def modify_before_serialization(self, context: $2T[Any]) -> Any:
                    request = context.request
                    operation = context.properties.get($3T)
                    if operation is None:
                        return request
                    changes: dict[str, str] = {}
                    for name in _ID_MEMBERS.get(operation.schema.id.name, ()):
                        value = getattr(request, name, None)
                        if isinstance(value, str) and "/" in value:
                            changes[name] = value.rsplit("/", 1)[-1]
                    return replace(request, **changes) if changes else request
            """;

    private static final String PLUGIN_MODULE = """
            def strip_id_prefix_plugin(config: $1T) -> None:
                config.interceptors.append($2T())
            """;

    private static final Symbol INTERCEPTOR_BASE = runtimeSymbol(
            "smithy_core.interceptors", "Interceptor", SmithyPythonDependency.SMITHY_CORE);
    private static final Symbol INPUT_CONTEXT = runtimeSymbol(
            "smithy_core.interceptors", "InputContext", SmithyPythonDependency.SMITHY_CORE);
    private static final Symbol OPERATION = runtimeSymbol(
            "smithy_core.client", "OPERATION", SmithyPythonDependency.SMITHY_CORE);

    @Override
    public List<RuntimeClientPlugin> getClientPlugins(GenerationContext context) {
        var moduleName = context.settings().moduleName();
        var interceptor = Symbol.builder()
                .name("StripIdPrefixInterceptor")
                .namespace(moduleName + "._private." + FILE, ".")
                .definitionFile("./src/" + moduleName + "/_private/" + FILE + ".py")
                .build();
        var plugin = SymbolReference.builder()
                .symbol(CodegenUtils.aioSymbol(context.settings(), FILE, "strip_id_prefix_plugin"))
                .build();

        return List.of(RuntimeClientPlugin.builder()
                .servicePredicate((model, service) -> isRoute53(service))
                .pythonPlugin(plugin)
                .writeAdditionalFiles(c -> {
                    var members = idMembers(c);
                    c.writerDelegator()
                            .useFileWriter(interceptor.getDefinitionFile(), interceptor.getNamespace(), writer -> {
                                writer.addStdlibImport("dataclasses", "replace");
                                writer.addStdlibImport("typing", "Any");
                                writer.write(INTERCEPTOR_MODULE,
                                        INTERCEPTOR_BASE,
                                        INPUT_CONTEXT,
                                        OPERATION,
                                        writer.consumer(w -> writeMembers(w, members)));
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

    /**
     * Maps each operation name to the Python names of its top-level input members that target
     * a Route 53 ID shape. Like botocore, nested members aren't stripped.
     */
    static Map<String, List<String>> idMembers(GenerationContext context) {
        Model model = context.model();
        var service = context.settings().service(model);
        var result = new LinkedHashMap<String, List<String>>();
        for (var operation : TopDownIndex.of(model).getContainedOperations(service)) {
            var names = new ArrayList<String>();
            var input = model.expectShape(operation.getInputShape());
            for (var member : input.members()) {
                if (ID_SHAPES.contains(member.getTarget())) {
                    names.add(context.symbolProvider().toMemberName(member));
                }
            }
            if (!names.isEmpty()) {
                result.put(operation.getId().getName(service), names);
            }
        }
        return result;
    }

    private static void writeMembers(PythonWriter writer, Map<String, List<String>> members) {
        for (var entry : members.entrySet()) {
            var names = new StringBuilder();
            for (var name : entry.getValue()) {
                names.append('"').append(name).append("\", ");
            }
            writer.write("    $S: ($L),", entry.getKey(), names.toString().strip());
        }
    }

    private static boolean isRoute53(ServiceShape service) {
        return service.getTrait(ServiceTrait.class)
                .map(trait -> trait.getSdkId().equals("Route 53"))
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
