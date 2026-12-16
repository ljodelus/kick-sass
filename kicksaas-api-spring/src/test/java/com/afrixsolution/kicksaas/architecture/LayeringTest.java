// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.architecture;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.junit.ArchTest;
import com.tngtech.archunit.lang.ArchRule;

/**
 * First rules of the structure, written by hand for the skeleton. The full set is generated from
 * contracts/modules.yaml later, and replaces this class.
 */
@AnalyzeClasses(
    packages = "com.afrixsolution.kicksaas",
    importOptions = ImportOption.DoNotIncludeTests.class)
class LayeringTest {

  @ArchTest
  static final ArchRule kernel_imports_no_module =
      noClasses()
          .that()
          .resideInAPackage("..kernel..")
          .should()
          .dependOnClassesThat()
          .resideInAnyPackage("..example..", "..bootstrap..");

  @ArchTest
  static final ArchRule domain_uses_no_framework =
      noClasses()
          .that()
          .resideInAPackage("..domain..")
          .should()
          .dependOnClassesThat()
          .resideInAnyPackage(
              "org.springframework..",
              "tools.jackson..",
              "com.fasterxml..",
              "jakarta..",
              "..generated..");

  @ArchTest
  static final ArchRule application_uses_no_generated_code =
      noClasses()
          .that()
          .resideInAnyPackage("..application..", "..api..")
          .should()
          .dependOnClassesThat()
          .resideInAPackage("..generated..");
}
