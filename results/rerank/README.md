# Rerank runs

Roles: `main` = frozen midterm configuration (Opus, prompt v2, all 20 candidates, 5 shuffled samples, direct calls, fusion w=0.5); `extra-haiku` and `secondary-nonzero` are the labeled additional configurations; `dev-exploration` runs are pilot history on the dev bugs, not formal results.

| role | run | model | prompt | samples | order | candidates shown | bugs | sample status | cost (USD) | in / out tokens | stability (mean tau) | grounded top-3 |
| --- | --- | --- | --- | ---: | --- | --- | ---: | --- | ---: | --- | --- | ---: |
| main | `langexp1023-opus-v2-k20-s5` | claude-opus-5-5 (low) | v2 | 5 | shuffle | all | 10 | ok | 2.1257 | 465355 / 13215 | 0.69 | 0.99 |
| main | `langfinal1130-opus-v2-k20-s5` | claude-opus-5-5 (low) | v2 | 5 | shuffle | all | 39 | ok | 7.5154 | 1616250 / 52518 | 0.65 | 0.97 |
| main | `math1129-opus-v2-k20-s5` | claude-opus-5-5 (low) | v2 | 5 | shuffle | all | 20 | ok | 4.6474 | 1023190 / 27732 | 0.76 | 0.99 |
| main | `mathfinal1130-opus-v2-k20-s5` | claude-opus-5-5 (low) | v2 | 5 | shuffle | all | 23 | ok | 5.0464 | 1102190 / 31880 | 0.81 | 1.00 |
| main | `opus-v2-k20-s5` | claude-opus-5-5 (low) | v2 | 5 | shuffle | all | 3 | ok | 0.7133 | 157325 / 4198 | 0.38 | 1.00 |
| extra-haiku | `haiku-v2-k20-s5` | claude-haiku-5-5 (low) | v2 | 5 | shuffle | all | 3 | ok | 0.0198 | 157325 / 8214 | 0.37 | 1.00 |
| extra-haiku | `langexp1023-haiku-v2-k20-s5` | claude-haiku-5-5 (low) | v2 | 5 | shuffle | all | 10 | ok | 0.0615 | 474907 / 27946 | 0.64 | 0.98 |
| extra-haiku | `langfinal1130-haiku-v2-k20-s5` | claude-haiku-5-5 (low) | v2 | 5 | shuffle | all | 39 | ok | 0.2125 | 1631978 / 98695 | 0.55 | 0.97 |
| extra-haiku | `math1129-haiku-v2-k20-s5` | claude-haiku-5-5 (low) | v2 | 5 | shuffle | all | 20 | ok, repaired | 0.1322 | 1043393 / 55748 | 0.57 | 1.00 |
| extra-haiku | `mathfinal1130-haiku-v2-k20-s5` | claude-haiku-5-5 (low) | v2 | 5 | shuffle | all | 23 | ok | 0.1458 | 1110283 / 69638 | 0.66 | 0.98 |
| secondary-nonzero | `langexp1023-opus-v2-nz-s5` | claude-opus-5-5 (low) | v2 | 5 | shuffle | Ochiai > 0 | 10 | ok | 1.4900 | 315520 / 11398 | 0.92 | 0.99 |
| secondary-nonzero | `opus-v2-s5` | claude-opus-5-5 (low) | v2 | 5 | shuffle | Ochiai > 0 | 3 | ok | 0.3319 | 67385 / 3116 | 1.00 | 1.00 |
| dev-exploration | `haiku-v1-s5` | claude-haiku-5-5 (low) | v1 | 5 | shuffle | Ochiai > 0 | 3 | ok | 0.0104 | 65810 / 7559 | 1.00 | 0.07 |
| dev-exploration | `haiku-v1-s5-allcand` | claude-haiku-5-5 (low) | v1 | 5 | shuffle | all | 3 | ok | 0.0194 | 156155 / 7579 | 0.44 | 0.02 |
| dev-exploration | `haiku-v1-s5-sbforder` | claude-haiku-5-5 (low) | v1 | 5 | sbfl | Ochiai > 0 | 3 | ok | 0.0101 | 65810 / 6984 | 1.00 | 0.05 |
| dev-exploration | `haiku-v2-s5-batch` | claude-haiku-5-5 (low) | v2 | 5 | shuffle | Ochiai > 0 | 3 | ok | 0.0053 | 67385 / 7800 | 1.00 | 1.00 |
| dev-exploration | `opus-v1-s1-sbforder` | claude-opus-5-5 (low) | v1 | 1 | sbfl | Ochiai > 0 | 3 | ok | 0.0651 | 13162 / 623 | - | 0.00 |
| dev-exploration | `opus-v1-s5` | claude-opus-5-5 (low) | v1 | 5 | shuffle | Ochiai > 0 | 3 | ok | 0.3240 | 65810 / 3037 | 1.00 | 0.00 |
| dev-exploration | `opus-v1-s5-allcand` | claude-opus-5-5 (low) | v1 | 5 | shuffle | all | 3 | ok | 0.6994 | 156155 / 3739 | 0.47 | 0.00 |
| dev-exploration | `opus-v2-s5-adaptive` | claude-opus-5-5 (low) | v2 | 5 | shuffle | Ochiai > 0 | 3 | ok | 0.2840 | 58753 / 2448 | 1.00 | 1.00 |

Top-1 per configuration (no correctness claim; C owns labels):

| run | bug | SBFL | single | mean | fused w=0.5 (mean) |
| --- | --- | --- | --- | --- | --- |
| `langexp1023-opus-v2-k20-s5` | Lang-5 | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale |
| `langexp1023-opus-v2-k20-s5` | Lang-6 | StringEscapeUtils#escapeCsv | StringEscapeUtils$CsvEscaper#translate | StringEscapeUtils$CsvEscaper#translate | StringEscapeUtils#escapeCsv |
| `langexp1023-opus-v2-k20-s5` | Lang-7 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langexp1023-opus-v2-k20-s5` | Lang-8 | FastDateParser$TextStrategy#isNumber | FastDatePrinter$TimeZoneNameRule#appendTo | FastDatePrinter$TimeZoneNameRule#appendTo | FastDatePrinter$TimeZoneNameRule#appendTo |
| `langexp1023-opus-v2-k20-s5` | Lang-9 | FastDateParser#getParsePattern | FastDateParser#init | FastDateParser#init | FastDateParser#parse |
| `langexp1023-opus-v2-k20-s5` | Lang-10 | FastDateParser#getParsePattern | FastDateParser#escapeRegex | FastDateParser#escapeRegex | FastDateParser$TextStrategy#setCalendar |
| `langexp1023-opus-v2-k20-s5` | Lang-11 | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random |
| `langexp1023-opus-v2-k20-s5` | Lang-12 | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random |
| `langexp1023-opus-v2-k20-s5` | Lang-13 | SerializationUtils#clone | SerializationUtils$ClassLoaderAwareObjectInputStream#resolveClass | SerializationUtils$ClassLoaderAwareObjectInputStream#resolveClass | SerializationUtils$ClassLoaderAwareObjectInputStream#resolveClass |
| `langexp1023-opus-v2-k20-s5` | Lang-14 | StringUtils#equals | StringUtils#equals | StringUtils#equals | StringUtils#equals |
| `langfinal1130-opus-v2-k20-s5` | Lang-15 | TypeUtils#getTypeArguments | TypeUtils#getTypeArguments | TypeUtils#getTypeArguments | TypeUtils#getTypeArguments |
| `langfinal1130-opus-v2-k20-s5` | Lang-16 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langfinal1130-opus-v2-k20-s5` | Lang-17 | StringEscapeUtils#escapeXml | CharSequenceTranslator#translate | CharSequenceTranslator#translate | StringEscapeUtils#escapeXml |
| `langfinal1130-opus-v2-k20-s5` | Lang-18 | FastDateFormat#format | FastDateFormat#parsePattern | FastDateFormat#parsePattern | FastDateFormat#parsePattern |
| `langfinal1130-opus-v2-k20-s5` | Lang-19 | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate |
| `langfinal1130-opus-v2-k20-s5` | Lang-20 | StringUtils#join | StringUtils#join | StringUtils#join | StringUtils#join |
| `langfinal1130-opus-v2-k20-s5` | Lang-21 | DateUtils#isSameLocalTime | DateUtils#isSameLocalTime | DateUtils#isSameLocalTime | DateUtils#isSameLocalTime |
| `langfinal1130-opus-v2-k20-s5` | Lang-22 | Fraction#getReducedFraction | Fraction#greatestCommonDivisor | Fraction#greatestCommonDivisor | Fraction#getReducedFraction |
| `langfinal1130-opus-v2-k20-s5` | Lang-23 | ExtendedMessageFormat#applyPattern | ExtendedMessageFormat#<init> | ExtendedMessageFormat#<init> | ExtendedMessageFormat#applyPattern |
| `langfinal1130-opus-v2-k20-s5` | Lang-24 | NumberUtils#createNumber | NumberUtils#isNumber | NumberUtils#isNumber | NumberUtils#isNumber |
| `langfinal1130-opus-v2-k20-s5` | Lang-25 | EntityArrays#ISO8859_1_ESCAPE | EntityArrays#ISO8859_1_ESCAPE | EntityArrays#ISO8859_1_ESCAPE | EntityArrays#ISO8859_1_ESCAPE |
| `langfinal1130-opus-v2-k20-s5` | Lang-26 | FastDateFormat#parsePattern | FastDateFormat#format | FastDateFormat#format | FastDateFormat#parsePattern |
| `langfinal1130-opus-v2-k20-s5` | Lang-27 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langfinal1130-opus-v2-k20-s5` | Lang-28 | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate |
| `langfinal1130-opus-v2-k20-s5` | Lang-29 | SystemUtils#toJavaVersionInt | SystemUtils#toJavaVersionInt | SystemUtils#toJavaVersionInt | SystemUtils#toJavaVersionInt |
| `langfinal1130-opus-v2-k20-s5` | Lang-30 | StringUtils#containsNone | StringUtils#containsNone | StringUtils#containsNone | StringUtils#containsNone |
| `langfinal1130-opus-v2-k20-s5` | Lang-31 | StringUtils#containsAny | StringUtils#containsAny | StringUtils#containsAny | StringUtils#containsAny |
| `langfinal1130-opus-v2-k20-s5` | Lang-32 | HashCodeBuilder#reflectionAppend | HashCodeBuilder#unregister | HashCodeBuilder#unregister | HashCodeBuilder#reflectionAppend |
| `langfinal1130-opus-v2-k20-s5` | Lang-33 | ClassUtils#toClass | ClassUtils#toClass | ClassUtils#toClass | ClassUtils#toClass |
| `langfinal1130-opus-v2-k20-s5` | Lang-34 | ToStringBuilder#reflectionToString | ToStringStyle#getRegistry | ToStringStyle#getRegistry | ReflectionToStringBuilder#appendFieldsIn |
| `langfinal1130-opus-v2-k20-s5` | Lang-35 | ArrayUtils#add | ArrayUtils#add | ArrayUtils#add | ArrayUtils#add |
| `langfinal1130-opus-v2-k20-s5` | Lang-36 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langfinal1130-opus-v2-k20-s5` | Lang-37 | ArrayUtils#addAll | ArrayUtils#addAll | ArrayUtils#addAll | ArrayUtils#addAll |
| `langfinal1130-opus-v2-k20-s5` | Lang-38 | FastDateFormat#format | FastDateFormat#format | FastDateFormat#format | FastDateFormat#format |
| `langfinal1130-opus-v2-k20-s5` | Lang-39 | StringUtils#replaceEach | StringUtils#replaceEach | StringUtils#replaceEach | StringUtils#replaceEach |
| `langfinal1130-opus-v2-k20-s5` | Lang-40 | StringUtils#containsIgnoreCase | StringUtils#containsIgnoreCase | StringUtils#containsIgnoreCase | StringUtils#containsIgnoreCase |
| `langfinal1130-opus-v2-k20-s5` | Lang-41 | ClassUtils#getPackageName | ClassUtils#getShortClassName | ClassUtils#getShortClassName | ClassUtils#getShortClassName |
| `langfinal1130-opus-v2-k20-s5` | Lang-42 | Entities#escape | Entities#escape | Entities#escape | Entities#escape |
| `langfinal1130-opus-v2-k20-s5` | Lang-43 | ExtendedMessageFormat#appendQuotedString | ExtendedMessageFormat#appendQuotedString | ExtendedMessageFormat#appendQuotedString | ExtendedMessageFormat#appendQuotedString |
| `langfinal1130-opus-v2-k20-s5` | Lang-44 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langfinal1130-opus-v2-k20-s5` | Lang-45 | WordUtils#abbreviate | WordUtils#abbreviate | WordUtils#abbreviate | WordUtils#abbreviate |
| `langfinal1130-opus-v2-k20-s5` | Lang-46 | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString |
| `langfinal1130-opus-v2-k20-s5` | Lang-47 | StrBuilder#getNullText | StrBuilder#appendFixedWidthPadLeft | StrBuilder#appendFixedWidthPadLeft | StrBuilder#appendFixedWidthPadLeft |
| `langfinal1130-opus-v2-k20-s5` | Lang-48 | EqualsBuilder#append | EqualsBuilder#append | EqualsBuilder#append | EqualsBuilder#append |
| `langfinal1130-opus-v2-k20-s5` | Lang-49 | Fraction#reduce | Fraction#reduce | Fraction#reduce | Fraction#reduce |
| `langfinal1130-opus-v2-k20-s5` | Lang-51 | BooleanUtils#toBoolean | BooleanUtils#toBoolean | BooleanUtils#toBoolean | BooleanUtils#toBoolean |
| `langfinal1130-opus-v2-k20-s5` | Lang-52 | StringEscapeUtils#escapeJavaScript | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString |
| `langfinal1130-opus-v2-k20-s5` | Lang-53 | DateUtils#modify | DateUtils#modify | DateUtils#modify | DateUtils#modify |
| `langfinal1130-opus-v2-k20-s5` | Lang-54 | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale |
| `math1129-opus-v2-k20-s5` | Math-1 | MathIllegalStateException#getLocalizedMessage | Fraction#<init> | Fraction#<init> | FractionConversionException#<init> |
| `math1129-opus-v2-k20-s5` | Math-2 | AbstractIntegerDistribution#sample | HypergeometricDistribution#getNumericalMean | HypergeometricDistribution#getNumericalMean | HypergeometricDistribution#getNumericalMean |
| `math1129-opus-v2-k20-s5` | Math-3 | MathArrays#linearCombination | MathArrays#linearCombination | MathArrays#linearCombination | MathArrays#linearCombination |
| `math1129-opus-v2-k20-s5` | Math-4 | SubLine#<init> | SubLine#intersection | SubLine#intersection | SubLine#intersection |
| `math1129-opus-v2-k20-s5` | Math-5 | Complex#reciprocal | Complex#reciprocal | Complex#reciprocal | Complex#reciprocal |
| `math1129-opus-v2-k20-s5` | Math-6 | BaseOptimizer#getIterations | CMAESOptimizer#doOptimize | BaseOptimizer#getIterations | BaseOptimizer#getIterations |
| `math1129-opus-v2-k20-s5` | Math-7 | AbstractIntegrator#acceptStep | AbstractIntegrator#acceptStep | AbstractIntegrator#acceptStep | AbstractIntegrator#acceptStep |
| `math1129-opus-v2-k20-s5` | Math-8 | DiscreteDistribution#<init> | DiscreteDistribution#sample | DiscreteDistribution#sample | DiscreteDistribution#sample |
| `math1129-opus-v2-k20-s5` | Math-9 | Line#revert | Line#revert | Line#revert | Line#revert |
| `math1129-opus-v2-k20-s5` | Math-10 | DSCompiler#atan2 | DSCompiler#atan2 | DSCompiler#atan2 | DSCompiler#atan2 |
| `math1129-opus-v2-k20-s5` | Math-11 | MultivariateNormalDistribution#density | MultivariateNormalDistribution#density | MultivariateNormalDistribution#density | MultivariateNormalDistribution#density |
| `math1129-opus-v2-k20-s5` | Math-12 | GammaDistribution#sample | BitsStreamGenerator#nextGaussian | BitsStreamGenerator#nextGaussian | LogNormalDistribution#sample |
| `math1129-opus-v2-k20-s5` | Math-13 | PolynomialFitter#<init> | DiagonalMatrix#getData | DiagonalMatrix#getData | PolynomialFitter#fit |
| `math1129-opus-v2-k20-s5` | Math-14 | PolynomialFitter#<init> | CurveFitter#fit | CurveFitter#fit | PolynomialFitter#fit |
| `math1129-opus-v2-k20-s5` | Math-15 | FastMath#pow | FastMath#pow | FastMath#pow | FastMath#pow |
| `math1129-opus-v2-k20-s5` | Math-16 | FastMath#cosh | FastMath#cosh | FastMath#cosh | FastMath#cosh |
| `math1129-opus-v2-k20-s5` | Math-17 | Dfp#multiply | Dfp#multiply | Dfp#multiply | Dfp#multiplyFast |
| `math1129-opus-v2-k20-s5` | Math-18 | BaseAbstractMultivariateSimpleBoundsOptimizer#optimize | CMAESOptimizer$FitnessFunction#encode | CMAESOptimizer$FitnessFunction#encode | CMAESOptimizer#initializeCMA |
| `math1129-opus-v2-k20-s5` | Math-19 | CMAESOptimizer#<init> | CMAESOptimizer#checkParameters | CMAESOptimizer#checkParameters | CMAESOptimizer#initializeCMA |
| `math1129-opus-v2-k20-s5` | Math-20 | CMAESOptimizer#<init> | CMAESOptimizer$FitnessFunction#value | CMAESOptimizer#doOptimize | CMAESOptimizer#doOptimize |
| `mathfinal1130-opus-v2-k20-s5` | Math-21 | RectangularCholeskyDecomposition#<init> | RectangularCholeskyDecomposition#<init> | RectangularCholeskyDecomposition#<init> | RectangularCholeskyDecomposition#<init> |
| `mathfinal1130-opus-v2-k20-s5` | Math-23 | FunctionUtils#add | BrentOptimizer#doOptimize | BrentOptimizer#doOptimize | BrentOptimizer#doOptimize |
| `mathfinal1130-opus-v2-k20-s5` | Math-24 | FunctionUtils#add | BrentOptimizer#doOptimize | BrentOptimizer#doOptimize | BrentOptimizer#doOptimize |
| `mathfinal1130-opus-v2-k20-s5` | Math-26 | Fraction#<init> | Fraction#<init> | Fraction#<init> | Fraction#<init> |
| `mathfinal1130-opus-v2-k20-s5` | Math-30 | MannWhitneyUTest#calculateAsymptoticPValue | MannWhitneyUTest#calculateAsymptoticPValue | MannWhitneyUTest#calculateAsymptoticPValue | MannWhitneyUTest#calculateAsymptoticPValue |
| `mathfinal1130-opus-v2-k20-s5` | Math-32 | PolyhedronsSet#<init> | PolygonsSet#computeGeometricalProperties | PolygonsSet#computeGeometricalProperties | PolygonsSet#computeGeometricalProperties |
| `mathfinal1130-opus-v2-k20-s5` | Math-33 | Relationship#oppositeRelationship | SimplexTableau#dropPhase1Objective | SimplexTableau#dropPhase1Objective | SimplexTableau#dropPhase1Objective |
| `mathfinal1130-opus-v2-k20-s5` | Math-34 | ListPopulation#addChromosomes | ListPopulation#iterator | ListPopulation#iterator | ListPopulation#iterator |
| `mathfinal1130-opus-v2-k20-s5` | Math-36 | BigFraction#floatValue | BigFraction#doubleValue | BigFraction#doubleValue | BigFraction#floatValue |
| `mathfinal1130-opus-v2-k20-s5` | Math-37 | Complex#valueOf | Complex#tanh | Complex#tanh | FastMath#cosh |
| `mathfinal1130-opus-v2-k20-s5` | Math-38 | BOBYQAOptimizer#caller | BOBYQAOptimizer#prelim | BOBYQAOptimizer#prelim | BOBYQAOptimizer#prelim |
| `mathfinal1130-opus-v2-k20-s5` | Math-39 | FastMath#nextAfter | EmbeddedRungeKuttaIntegrator#integrate | EmbeddedRungeKuttaIntegrator#integrate | DormandPrince853StepInterpolator#doFinalize |
| `mathfinal1130-opus-v2-k20-s5` | Math-40 | BracketingNthOrderBrentSolver#solve | BracketingNthOrderBrentSolver#doSolve | BracketingNthOrderBrentSolver#doSolve | BracketingNthOrderBrentSolver#solve |
| `mathfinal1130-opus-v2-k20-s5` | Math-41 | Variance#evaluate | Variance#evaluate | Variance#evaluate | Variance#evaluate |
| `mathfinal1130-opus-v2-k20-s5` | Math-42 | SimplexSolver#solvePhase1 | SimplexTableau#getSolution | SimplexTableau#getSolution | SimplexTableau#dropPhase1Objective |
| `mathfinal1130-opus-v2-k20-s5` | Math-43 | SummaryStatistics#checkEmpty | SummaryStatistics#addValue | SummaryStatistics#addValue | SummaryStatistics#setVarianceImpl |
| `mathfinal1130-opus-v2-k20-s5` | Math-44 | AdaptiveStepsizeIntegrator#initializeStep | AbstractIntegrator#acceptStep | AbstractIntegrator#acceptStep | AbstractIntegrator#acceptStep |
| `mathfinal1130-opus-v2-k20-s5` | Math-45 | OpenMapRealMatrix#<init> | OpenMapRealMatrix#<init> | OpenMapRealMatrix#<init> | OpenMapRealMatrix#<init> |
| `mathfinal1130-opus-v2-k20-s5` | Math-46 | Complex#divide | Complex#divide | Complex#divide | Complex#divide |
| `mathfinal1130-opus-v2-k20-s5` | Math-47 | Complex#toString | Complex#divide | Complex#divide | Complex#divide |
| `mathfinal1130-opus-v2-k20-s5` | Math-48 | BaseAbstractUnivariateRealSolver#incrementEvaluationCount | BaseSecantSolver#doSolve | BaseSecantSolver#doSolve | BaseAbstractUnivariateRealSolver#incrementEvaluationCount |
| `mathfinal1130-opus-v2-k20-s5` | Math-49 | MathRuntimeException#buildMessage | OpenMapRealVector#ebeMultiply | OpenMapRealVector#ebeMultiply | OpenMapRealVector#ebeMultiply |
| `mathfinal1130-opus-v2-k20-s5` | Math-50 | BaseSecantSolver#doSolve | BaseSecantSolver#doSolve | BaseSecantSolver#doSolve | BaseSecantSolver#doSolve |
| `opus-v2-k20-s5` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v2-k20-s5` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v2-k20-s5` | Lang-4 | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#<init> | LookupTranslator#translate |
| `haiku-v2-k20-s5` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v2-k20-s5` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v2-k20-s5` | Lang-4 | LookupTranslator#translate | LookupTranslator#translate | LookupTranslator#translate | LookupTranslator#translate |
| `langexp1023-haiku-v2-k20-s5` | Lang-5 | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale |
| `langexp1023-haiku-v2-k20-s5` | Lang-6 | StringEscapeUtils#escapeCsv | StringEscapeUtils$CsvEscaper#translate | StringEscapeUtils$CsvEscaper#translate | StringEscapeUtils$CsvEscaper#translate |
| `langexp1023-haiku-v2-k20-s5` | Lang-7 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langexp1023-haiku-v2-k20-s5` | Lang-8 | FastDateParser$TextStrategy#isNumber | FastDatePrinter$TimeZoneNameRule#appendTo | FastDatePrinter$TimeZoneNameRule#appendTo | FastDatePrinter$TimeZoneNameRule#appendTo |
| `langexp1023-haiku-v2-k20-s5` | Lang-9 | FastDateParser#getParsePattern | FastDateParser#escapeRegex | FastDateParser#escapeRegex | FastDateParser#getStrategy |
| `langexp1023-haiku-v2-k20-s5` | Lang-10 | FastDateParser#getParsePattern | FastDateParser$TextStrategy#addRegex | FastDateParser#escapeRegex | FastDateParser$TextStrategy#setCalendar |
| `langexp1023-haiku-v2-k20-s5` | Lang-11 | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random |
| `langexp1023-haiku-v2-k20-s5` | Lang-12 | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random |
| `langexp1023-haiku-v2-k20-s5` | Lang-13 | SerializationUtils#clone | SerializationUtils$ClassLoaderAwareObjectInputStream#resolveClass | SerializationUtils$ClassLoaderAwareObjectInputStream#resolveClass | SerializationUtils$ClassLoaderAwareObjectInputStream#resolveClass |
| `langexp1023-haiku-v2-k20-s5` | Lang-14 | StringUtils#equals | StringUtils#equals | StringUtils#equals | StringUtils#equals |
| `langfinal1130-haiku-v2-k20-s5` | Lang-15 | TypeUtils#getTypeArguments | TypeUtils#getTypeArguments | TypeUtils#getTypeArguments | TypeUtils#getTypeArguments |
| `langfinal1130-haiku-v2-k20-s5` | Lang-16 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langfinal1130-haiku-v2-k20-s5` | Lang-17 | StringEscapeUtils#escapeXml | CharSequenceTranslator#translate | CharSequenceTranslator#translate | StringEscapeUtils#escapeXml |
| `langfinal1130-haiku-v2-k20-s5` | Lang-18 | FastDateFormat#format | FastDateFormat#parsePattern | FastDateFormat#parsePattern | FastDateFormat#parsePattern |
| `langfinal1130-haiku-v2-k20-s5` | Lang-19 | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate |
| `langfinal1130-haiku-v2-k20-s5` | Lang-20 | StringUtils#join | StringUtils#join | StringUtils#join | StringUtils#join |
| `langfinal1130-haiku-v2-k20-s5` | Lang-21 | DateUtils#isSameLocalTime | DateUtils#isSameLocalTime | DateUtils#isSameLocalTime | DateUtils#isSameLocalTime |
| `langfinal1130-haiku-v2-k20-s5` | Lang-22 | Fraction#getReducedFraction | Fraction#greatestCommonDivisor | Fraction#greatestCommonDivisor | Fraction#getReducedFraction |
| `langfinal1130-haiku-v2-k20-s5` | Lang-23 | ExtendedMessageFormat#applyPattern | ExtendedMessageFormat#<init> | ExtendedMessageFormat#<init> | ExtendedMessageFormat#applyPattern |
| `langfinal1130-haiku-v2-k20-s5` | Lang-24 | NumberUtils#createNumber | NumberUtils#isNumber | NumberUtils#isNumber | NumberUtils#isNumber |
| `langfinal1130-haiku-v2-k20-s5` | Lang-25 | EntityArrays#ISO8859_1_ESCAPE | EntityArrays#ISO8859_1_ESCAPE | EntityArrays#ISO8859_1_ESCAPE | EntityArrays#ISO8859_1_ESCAPE |
| `langfinal1130-haiku-v2-k20-s5` | Lang-26 | FastDateFormat#parsePattern | FastDateFormat#format | FastDateFormat#format | FastDateFormat#format |
| `langfinal1130-haiku-v2-k20-s5` | Lang-27 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langfinal1130-haiku-v2-k20-s5` | Lang-28 | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate | NumericEntityUnescaper#translate |
| `langfinal1130-haiku-v2-k20-s5` | Lang-29 | SystemUtils#toJavaVersionInt | SystemUtils#toJavaVersionInt | SystemUtils#toJavaVersionInt | SystemUtils#toJavaVersionInt |
| `langfinal1130-haiku-v2-k20-s5` | Lang-30 | StringUtils#containsNone | StringUtils#containsNone | StringUtils#containsNone | StringUtils#containsNone |
| `langfinal1130-haiku-v2-k20-s5` | Lang-31 | StringUtils#containsAny | StringUtils#containsAny | StringUtils#containsAny | StringUtils#containsAny |
| `langfinal1130-haiku-v2-k20-s5` | Lang-32 | HashCodeBuilder#reflectionAppend | HashCodeBuilder#reflectionAppend | HashCodeBuilder#unregister | HashCodeBuilder#reflectionAppend |
| `langfinal1130-haiku-v2-k20-s5` | Lang-33 | ClassUtils#toClass | ClassUtils#toClass | ClassUtils#toClass | ClassUtils#toClass |
| `langfinal1130-haiku-v2-k20-s5` | Lang-34 | ToStringBuilder#reflectionToString | ReflectionToStringBuilder#toString | ReflectionToStringBuilder#toString | ToStringStyle#reflectionAppendArrayDetail |
| `langfinal1130-haiku-v2-k20-s5` | Lang-35 | ArrayUtils#add | ArrayUtils#add | ArrayUtils#add | ArrayUtils#add |
| `langfinal1130-haiku-v2-k20-s5` | Lang-36 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langfinal1130-haiku-v2-k20-s5` | Lang-37 | ArrayUtils#addAll | ArrayUtils#addAll | ArrayUtils#addAll | ArrayUtils#addAll |
| `langfinal1130-haiku-v2-k20-s5` | Lang-38 | FastDateFormat#format | FastDateFormat#format | FastDateFormat#format | FastDateFormat#format |
| `langfinal1130-haiku-v2-k20-s5` | Lang-39 | StringUtils#replaceEach | StringUtils#replaceEach | StringUtils#replaceEach | StringUtils#replaceEach |
| `langfinal1130-haiku-v2-k20-s5` | Lang-40 | StringUtils#containsIgnoreCase | StringUtils#containsIgnoreCase | StringUtils#containsIgnoreCase | StringUtils#containsIgnoreCase |
| `langfinal1130-haiku-v2-k20-s5` | Lang-41 | ClassUtils#getPackageName | ClassUtils#getShortClassName | ClassUtils#getShortClassName | ClassUtils#getShortClassName |
| `langfinal1130-haiku-v2-k20-s5` | Lang-42 | Entities#escape | Entities#escape | Entities#escape | Entities#escape |
| `langfinal1130-haiku-v2-k20-s5` | Lang-43 | ExtendedMessageFormat#appendQuotedString | ExtendedMessageFormat#appendQuotedString | ExtendedMessageFormat#appendQuotedString | ExtendedMessageFormat#appendQuotedString |
| `langfinal1130-haiku-v2-k20-s5` | Lang-44 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langfinal1130-haiku-v2-k20-s5` | Lang-45 | WordUtils#abbreviate | WordUtils#abbreviate | WordUtils#abbreviate | WordUtils#abbreviate |
| `langfinal1130-haiku-v2-k20-s5` | Lang-46 | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString |
| `langfinal1130-haiku-v2-k20-s5` | Lang-47 | StrBuilder#getNullText | StrBuilder#appendFixedWidthPadLeft | StrBuilder#appendFixedWidthPadLeft | StrBuilder#appendFixedWidthPadLeft |
| `langfinal1130-haiku-v2-k20-s5` | Lang-48 | EqualsBuilder#append | EqualsBuilder#append | EqualsBuilder#append | EqualsBuilder#append |
| `langfinal1130-haiku-v2-k20-s5` | Lang-49 | Fraction#reduce | Fraction#greatestCommonDivisor | Fraction#greatestCommonDivisor | Fraction#reduce |
| `langfinal1130-haiku-v2-k20-s5` | Lang-51 | BooleanUtils#toBoolean | BooleanUtils#toBoolean | BooleanUtils#toBoolean | BooleanUtils#toBoolean |
| `langfinal1130-haiku-v2-k20-s5` | Lang-52 | StringEscapeUtils#escapeJavaScript | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString | StringEscapeUtils#escapeJavaStyleString |
| `langfinal1130-haiku-v2-k20-s5` | Lang-53 | DateUtils#modify | DateUtils#modify | DateUtils#modify | DateUtils#modify |
| `langfinal1130-haiku-v2-k20-s5` | Lang-54 | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale |
| `math1129-haiku-v2-k20-s5` | Math-1 | MathIllegalStateException#getLocalizedMessage | Fraction#<init> | Fraction#<init> | FractionConversionException#<init> |
| `math1129-haiku-v2-k20-s5` | Math-2 | AbstractIntegerDistribution#sample | HypergeometricDistribution#getNumericalMean | AbstractIntegerDistribution#inverseCumulativeProbability | HypergeometricDistribution#getNumericalMean |
| `math1129-haiku-v2-k20-s5` | Math-3 | MathArrays#linearCombination | MathArrays#linearCombination | MathArrays#linearCombination | MathArrays#linearCombination |
| `math1129-haiku-v2-k20-s5` | Math-4 | SubLine#<init> | SubLine#<init> | SubLine#intersection | SubLine#intersection |
| `math1129-haiku-v2-k20-s5` | Math-5 | Complex#reciprocal | Complex#reciprocal | Complex#reciprocal | Complex#reciprocal |
| `math1129-haiku-v2-k20-s5` | Math-6 | BaseOptimizer#getIterations | BaseOptimizer#getIterations | BaseOptimizer#getIterations | BaseOptimizer#getIterations |
| `math1129-haiku-v2-k20-s5` | Math-7 | AbstractIntegrator#acceptStep | EventState#evaluateStep | EventState#evaluateStep | AbstractIntegrator#acceptStep |
| `math1129-haiku-v2-k20-s5` | Math-8 | DiscreteDistribution#<init> | DiscreteDistribution#sample | DiscreteDistribution#sample | DiscreteDistribution#sample |
| `math1129-haiku-v2-k20-s5` | Math-9 | Line#revert | Line#revert | Line#revert | Line#revert |
| `math1129-haiku-v2-k20-s5` | Math-10 | DSCompiler#atan2 | DSCompiler#atan2 | DSCompiler#atan2 | DSCompiler#atan2 |
| `math1129-haiku-v2-k20-s5` | Math-11 | MultivariateNormalDistribution#density | MultivariateNormalDistribution#density | MultivariateNormalDistribution#density | MultivariateNormalDistribution#density |
| `math1129-haiku-v2-k20-s5` | Math-12 | GammaDistribution#sample | BitsStreamGenerator#nextGaussian | BitsStreamGenerator#nextGaussian | AbstractRealDistribution#reseedRandomGenerator |
| `math1129-haiku-v2-k20-s5` | Math-13 | PolynomialFitter#<init> | DiagonalMatrix#getData | CurveFitter#fit | CurveFitter#fit |
| `math1129-haiku-v2-k20-s5` | Math-14 | PolynomialFitter#<init> | CurveFitter#fit | CurveFitter#fit | PolynomialFitter#fit |
| `math1129-haiku-v2-k20-s5` | Math-15 | FastMath#pow | FastMath#pow | FastMath#pow | FastMath#pow |
| `math1129-haiku-v2-k20-s5` | Math-16 | FastMath#cosh | FastMath#cosh | FastMath#cosh | FastMath#cosh |
| `math1129-haiku-v2-k20-s5` | Math-17 | Dfp#multiply | Dfp#multiplyFast | Dfp#multiplyFast | Dfp#multiplyFast |
| `math1129-haiku-v2-k20-s5` | Math-18 | BaseAbstractMultivariateSimpleBoundsOptimizer#optimize | CMAESOptimizer$FitnessFunction#value | CMAESOptimizer$FitnessFunction#value | CMAESOptimizer$FitnessFunction#value |
| `math1129-haiku-v2-k20-s5` | Math-19 | CMAESOptimizer#<init> | CMAESOptimizer#checkParameters | CMAESOptimizer#checkParameters | CMAESOptimizer#initializeCMA |
| `math1129-haiku-v2-k20-s5` | Math-20 | CMAESOptimizer#<init> | CMAESOptimizer$FitnessFunction#value | CMAESOptimizer$FitnessFunction#value | CMAESOptimizer$FitnessFunction#repair |
| `mathfinal1130-haiku-v2-k20-s5` | Math-21 | RectangularCholeskyDecomposition#<init> | RectangularCholeskyDecomposition#<init> | RectangularCholeskyDecomposition#<init> | RectangularCholeskyDecomposition#<init> |
| `mathfinal1130-haiku-v2-k20-s5` | Math-23 | FunctionUtils#add | BrentOptimizer#doOptimize | BrentOptimizer#doOptimize | BrentOptimizer#doOptimize |
| `mathfinal1130-haiku-v2-k20-s5` | Math-24 | FunctionUtils#add | BrentOptimizer#doOptimize | BrentOptimizer#doOptimize | BrentOptimizer#doOptimize |
| `mathfinal1130-haiku-v2-k20-s5` | Math-26 | Fraction#<init> | Fraction#<init> | Fraction#<init> | Fraction#<init> |
| `mathfinal1130-haiku-v2-k20-s5` | Math-30 | MannWhitneyUTest#calculateAsymptoticPValue | MannWhitneyUTest#calculateAsymptoticPValue | MannWhitneyUTest#calculateAsymptoticPValue | MannWhitneyUTest#calculateAsymptoticPValue |
| `mathfinal1130-haiku-v2-k20-s5` | Math-32 | PolyhedronsSet#<init> | SubPlane#split | PolygonsSet#computeGeometricalProperties | PolygonsSet#computeGeometricalProperties |
| `mathfinal1130-haiku-v2-k20-s5` | Math-33 | Relationship#oppositeRelationship | SimplexTableau#getSolution | SimplexTableau#dropPhase1Objective | SimplexTableau#getSolution |
| `mathfinal1130-haiku-v2-k20-s5` | Math-34 | ListPopulation#addChromosomes | ListPopulation#iterator | ListPopulation#iterator | ListPopulation#iterator |
| `mathfinal1130-haiku-v2-k20-s5` | Math-36 | BigFraction#floatValue | BigFraction#doubleValue | BigFraction#doubleValue | BigFraction#floatValue |
| `mathfinal1130-haiku-v2-k20-s5` | Math-37 | Complex#valueOf | Complex#tanh | Complex#tanh | FastMath#sinh |
| `mathfinal1130-haiku-v2-k20-s5` | Math-38 | BOBYQAOptimizer#caller | BOBYQAOptimizer#prelim | BOBYQAOptimizer#prelim | BOBYQAOptimizer#prelim |
| `mathfinal1130-haiku-v2-k20-s5` | Math-39 | FastMath#nextAfter | EmbeddedRungeKuttaIntegrator#integrate | AdaptiveStepsizeIntegrator#initializeStep | FastMath#nextAfter |
| `mathfinal1130-haiku-v2-k20-s5` | Math-40 | BracketingNthOrderBrentSolver#solve | BracketingNthOrderBrentSolver#doSolve | BracketingNthOrderBrentSolver#doSolve | BracketingNthOrderBrentSolver#solve |
| `mathfinal1130-haiku-v2-k20-s5` | Math-41 | Variance#evaluate | Variance#evaluate | Variance#evaluate | Variance#evaluate |
| `mathfinal1130-haiku-v2-k20-s5` | Math-42 | SimplexSolver#solvePhase1 | SimplexTableau#getSolution | SimplexTableau#getSolution | SimplexTableau#getSolution |
| `mathfinal1130-haiku-v2-k20-s5` | Math-43 | SummaryStatistics#checkEmpty | SummaryStatistics#addValue | SummaryStatistics#addValue | SummaryStatistics#setGeoMeanImpl |
| `mathfinal1130-haiku-v2-k20-s5` | Math-44 | AdaptiveStepsizeIntegrator#initializeStep | EventState#evaluateStep | EventState#evaluateStep | EventState#reset |
| `mathfinal1130-haiku-v2-k20-s5` | Math-45 | OpenMapRealMatrix#<init> | OpenIntToDoubleHashMap#computeCapacity | OpenMapRealMatrix#<init> | OpenMapRealMatrix#<init> |
| `mathfinal1130-haiku-v2-k20-s5` | Math-46 | Complex#divide | Complex#divide | Complex#divide | Complex#divide |
| `mathfinal1130-haiku-v2-k20-s5` | Math-47 | Complex#toString | Complex#divide | Complex#divide | Complex#divide |
| `mathfinal1130-haiku-v2-k20-s5` | Math-48 | BaseAbstractUnivariateRealSolver#incrementEvaluationCount | BaseSecantSolver#doSolve | BaseSecantSolver#doSolve | BaseAbstractUnivariateRealSolver#incrementEvaluationCount |
| `mathfinal1130-haiku-v2-k20-s5` | Math-49 | MathRuntimeException#buildMessage | OpenMapRealVector#ebeMultiply | OpenMapRealVector#ebeMultiply | OpenMapRealVector#ebeMultiply |
| `mathfinal1130-haiku-v2-k20-s5` | Math-50 | BaseSecantSolver#doSolve | BaseSecantSolver#doSolve | BaseSecantSolver#doSolve | BaseSecantSolver#doSolve |
| `langexp1023-opus-v2-nz-s5` | Lang-5 | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale | LocaleUtils#toLocale |
| `langexp1023-opus-v2-nz-s5` | Lang-6 | StringEscapeUtils#escapeCsv | StringEscapeUtils$CsvEscaper#translate | StringEscapeUtils$CsvEscaper#translate | StringEscapeUtils#escapeCsv |
| `langexp1023-opus-v2-nz-s5` | Lang-7 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `langexp1023-opus-v2-nz-s5` | Lang-8 | FastDateParser$TextStrategy#isNumber | FastDatePrinter$TimeZoneNameRule#appendTo | FastDatePrinter$TimeZoneNameRule#appendTo | FastDatePrinter$TimeZoneNameRule#appendTo |
| `langexp1023-opus-v2-nz-s5` | Lang-9 | FastDateParser#getParsePattern | FastDateParser#init | FastDateParser#init | FastDateParser#parse |
| `langexp1023-opus-v2-nz-s5` | Lang-10 | FastDateParser#getParsePattern | FastDateParser#escapeRegex | FastDateParser#escapeRegex | FastDateParser$TextStrategy#setCalendar |
| `langexp1023-opus-v2-nz-s5` | Lang-11 | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random |
| `langexp1023-opus-v2-nz-s5` | Lang-12 | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random | RandomStringUtils#random |
| `langexp1023-opus-v2-nz-s5` | Lang-13 | SerializationUtils#clone | SerializationUtils$ClassLoaderAwareObjectInputStream#resolveClass | SerializationUtils$ClassLoaderAwareObjectInputStream#resolveClass | SerializationUtils$ClassLoaderAwareObjectInputStream#resolveClass |
| `langexp1023-opus-v2-nz-s5` | Lang-14 | StringUtils#equals | StringUtils#equals | StringUtils#equals | StringUtils#equals |
| `opus-v2-s5` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v2-s5` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v2-s5` | Lang-4 | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#<init> | LookupTranslator#translate |
| `haiku-v1-s5` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v1-s5` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v1-s5` | Lang-4 | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#<init> | LookupTranslator#translate |
| `haiku-v1-s5-allcand` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v1-s5-allcand` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v1-s5-allcand` | Lang-4 | LookupTranslator#translate | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#translate |
| `haiku-v1-s5-sbforder` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v1-s5-sbforder` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v1-s5-sbforder` | Lang-4 | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#<init> | LookupTranslator#translate |
| `haiku-v2-s5-batch` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v2-s5-batch` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `haiku-v2-s5-batch` | Lang-4 | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#<init> | LookupTranslator#translate |
| `opus-v1-s1-sbforder` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v1-s1-sbforder` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v1-s1-sbforder` | Lang-4 | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#<init> | LookupTranslator#translate |
| `opus-v1-s5` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v1-s5` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v1-s5` | Lang-4 | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#<init> | LookupTranslator#translate |
| `opus-v1-s5-allcand` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v1-s5-allcand` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v1-s5-allcand` | Lang-4 | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#<init> | LookupTranslator#translate |
| `opus-v2-s5-adaptive` | Lang-1 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v2-s5-adaptive` | Lang-3 | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber | NumberUtils#createNumber |
| `opus-v2-s5-adaptive` | Lang-4 | LookupTranslator#translate | LookupTranslator#<init> | LookupTranslator#<init> | LookupTranslator#translate |

Output contract: [docs/person_b_output_contract.md](../../docs/person_b_output_contract.md)
