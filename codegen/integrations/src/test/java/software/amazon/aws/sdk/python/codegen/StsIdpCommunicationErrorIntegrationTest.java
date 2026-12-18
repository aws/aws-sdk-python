/*
 * Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
 * SPDX-License-Identifier: Apache-2.0
 */
package software.amazon.aws.sdk.python.codegen;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;
import software.amazon.smithy.aws.traits.ServiceTrait;
import software.amazon.smithy.build.MockManifest;
import software.amazon.smithy.model.Model;
import software.amazon.smithy.model.shapes.ServiceShape;
import software.amazon.smithy.python.codegen.GenerationContext;
import software.amazon.smithy.python.codegen.PythonSettings;
import software.amazon.smithy.python.codegen.PythonSymbolProvider;
import software.amazon.smithy.python.codegen.writer.PythonDelegator;

public class StsIdpCommunicationErrorIntegrationTest {

    @Test
    public void appliesOnlyToSts() {
        assertEquals(List.of(true, false), List.of(matches("STS"), matches("SSO OIDC")));
    }

    private static boolean matches(String sdkId) {
        var service = ServiceShape.builder()
                .id("com.amazonaws.sts#AWSSecurityTokenServiceV20110615")
                .version("2011-06-15")
                .addTrait(ServiceTrait.builder()
                        .sdkId(sdkId)
                        .arnNamespace("sts")
                        .cloudFormationName("STS")
                        .cloudTrailEventSource("sts.amazonaws.com")
                        .endpointPrefix("sts")
                        .build())
                .build();
        var model = Model.builder().addShape(service).build();
        var settings = PythonSettings.builder()
                .service(service.getId())
                .moduleName("aws_sdk_sts")
                .moduleVersion("0.0.1")
                .build();
        var manifest = new MockManifest();
        var symbolProvider = new PythonSymbolProvider(model, settings);
        var context = GenerationContext.builder()
                .model(model)
                .settings(settings)
                .fileManifest(manifest)
                .symbolProvider(symbolProvider)
                .writerDelegator(new PythonDelegator(manifest, symbolProvider, settings))
                .build();
        var plugins = new StsIdpCommunicationErrorIntegration().getClientPlugins(context);
        return plugins.get(0).matchesService(model, service);
    }
}
