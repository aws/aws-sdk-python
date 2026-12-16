/*
 * Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
 * SPDX-License-Identifier: Apache-2.0
 */
package software.amazon.aws.sdk.python.codegen;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import software.amazon.smithy.aws.traits.ServiceTrait;
import software.amazon.smithy.build.MockManifest;
import software.amazon.smithy.model.Model;
import software.amazon.smithy.model.shapes.MemberShape;
import software.amazon.smithy.model.shapes.OperationShape;
import software.amazon.smithy.model.shapes.ServiceShape;
import software.amazon.smithy.model.shapes.StringShape;
import software.amazon.smithy.model.shapes.StructureShape;
import software.amazon.smithy.model.traits.InputTrait;
import software.amazon.smithy.python.codegen.GenerationContext;
import software.amazon.smithy.python.codegen.PythonSettings;
import software.amazon.smithy.python.codegen.PythonSymbolProvider;
import software.amazon.smithy.python.codegen.writer.PythonDelegator;

public class Route53IdPrefixIntegrationTest {

    private static final String NAMESPACE = "com.amazonaws.route53";

    @Test
    public void appliesOnlyToRoute53() {
        assertEquals(List.of(true, false), List.of(matches("Route 53"), matches("Route 53 Domains")));
    }

    @Test
    public void mapsTopLevelMembersThatTargetIdShapes() {
        var resourceId = StringShape.builder().id(NAMESPACE + "#ResourceId").build();
        var changeId = StringShape.builder().id(NAMESPACE + "#ChangeId").build();
        var tagResourceId = StringShape.builder().id(NAMESPACE + "#TagResourceId").build();
        var name = StringShape.builder().id(NAMESPACE + "#Name").build();

        var getZone = operation("GetHostedZone", member("Id", resourceId), member("Name", name));
        var getChange = operation("GetChange", member("Id", changeId));
        var tag = operation("ChangeTagsForResource", member("ResourceId", tagResourceId));
        var batch = operation("GetHostedZoneChangeBatch",
                member("HostedZoneId", resourceId),
                member("ChangeId", resourceId));

        var model = Model.builder()
                .addShapes(resourceId, changeId, tagResourceId, name)
                .addShapes(getZone.input(), getChange.input(), tag.input(), batch.input())
                .addShapes(getZone.operation(), getChange.operation(), tag.operation(), batch.operation())
                .addShape(service("Route 53",
                        getZone.operation(),
                        getChange.operation(),
                        tag.operation(),
                        batch.operation()))
                .build();

        assertEquals(
                Map.of(
                        "GetHostedZone",
                        List.of("id"),
                        "GetChange",
                        List.of("id"),
                        "GetHostedZoneChangeBatch",
                        List.of("hosted_zone_id", "change_id")),
                Route53IdPrefixIntegration.idMembers(context(model)));
    }

    private record Op(OperationShape operation, StructureShape input) {}

    private static Op operation(String name, MemberShape.Builder... members) {
        var input = StructureShape.builder().id(NAMESPACE + "#" + name + "Request").addTrait(new InputTrait());
        for (var member : members) {
            input.addMember(member.id(NAMESPACE + "#" + name + "Request$" + member.getId().getMember().get())
                    .build());
        }
        var built = input.build();
        var operation = OperationShape.builder().id(NAMESPACE + "#" + name).input(built).build();
        return new Op(operation, built);
    }

    private static MemberShape.Builder member(String name, StringShape target) {
        return MemberShape.builder().id(NAMESPACE + "#Placeholder$" + name).target(target);
    }

    private static boolean matches(String sdkId) {
        var service = service(sdkId);
        var model = Model.builder().addShape(service).build();
        var plugins = new Route53IdPrefixIntegration().getClientPlugins(context(model));
        return plugins.get(0).matchesService(model, service);
    }

    private static ServiceShape service(String sdkId, OperationShape... operations) {
        var builder = ServiceShape.builder()
                .id(NAMESPACE + "#AWSDnsV20130401")
                .version("2013-04-01")
                .addTrait(ServiceTrait.builder()
                        .sdkId(sdkId)
                        .arnNamespace("route53")
                        .cloudFormationName("Route53")
                        .cloudTrailEventSource("route53.amazonaws.com")
                        .endpointPrefix("route53")
                        .build());
        for (var operation : operations) {
            builder.addOperation(operation);
        }
        return builder.build();
    }

    private static GenerationContext context(Model model) {
        var settings = PythonSettings.builder()
                .service(model.getServiceShapes().iterator().next().getId())
                .moduleName("aws_sdk_route_53")
                .moduleVersion("0.0.1")
                .build();
        var manifest = new MockManifest();
        var symbolProvider = new PythonSymbolProvider(model, settings);
        return GenerationContext.builder()
                .model(model)
                .settings(settings)
                .fileManifest(manifest)
                .symbolProvider(symbolProvider)
                .writerDelegator(new PythonDelegator(manifest, symbolProvider, settings))
                .build();
    }
}
